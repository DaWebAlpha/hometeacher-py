"""Integration tests exercising the FastAPI app with TestClient."""

from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.exceptions import HTTPException as StarletteHTTPException
from server.src.app import app
from server.src.config import Config
from server.src.constants import HTTP_STATUS
from server.src.errors import (
    AppError,
    BadRequestError,
    ConflictError,
    ForbiddenError,
    InternalServerError,
    NotFoundError,
    TooManyRequestsError,
    UnauthenticatedError,
)
from server.src.middlewares import error_handler_middleware as error_handler_module
from server.src.middlewares.error_handler_middleware import error_handler_middleware
from server.src.middlewares.not_found_middleware import not_found_middleware


def _build_error_test_app() -> FastAPI:
    """Create a FastAPI app wired with the same exception handlers as ``server.src.app``."""
    test_app = FastAPI()

    @test_app.exception_handler(AppError)
    async def handle_app_error(request, exc: AppError):
        return error_handler_middleware(request, exc)

    @test_app.exception_handler(StarletteHTTPException)
    async def handle_http_error(request, exc: StarletteHTTPException):
        if exc.status_code == HTTP_STATUS.NOT_FOUND:
            try:
                not_found_middleware(request)
            except AppError as not_found_err:
                return error_handler_middleware(request, not_found_err)
        return error_handler_middleware(
            request,
            AppError(message=str(exc.detail), code="HTTP_ERROR", status_code=exc.status_code),
        )

    @test_app.exception_handler(Exception)
    async def handle_unhandled(request, exc: Exception):
        return error_handler_middleware(request, exc)

    @test_app.get("/err/400")
    def err_400():
        raise BadRequestError(message="Invalid payload", details={"field": "email"})

    @test_app.get("/err/401")
    def err_401():
        raise UnauthenticatedError(message="Missing token")

    @test_app.get("/err/403")
    def err_403():
        raise ForbiddenError(message="Denied")

    @test_app.get("/err/404")
    def err_404():
        raise NotFoundError(message="Tutor missing", details={"id": 42})

    @test_app.get("/err/409")
    def err_409():
        raise ConflictError(message="Duplicate email")

    @test_app.get("/err/429")
    def err_429():
        raise TooManyRequestsError(message="Slow down")

    @test_app.get("/err/500")
    def err_500():
        raise InternalServerError(message="Service unavailable")

    @test_app.get("/err/base")
    def err_base():
        raise AppError(message="Base error", code="BASE_ERR", status_code=HTTP_STATUS.BAD_REQUEST)

    @test_app.get("/boom")
    def boom():
        raise RuntimeError("Sensitive internal failure")

    return test_app


def test_health_returns_200():
    client = TestClient(app)
    res = client.get("/health", headers={"Accept": "application/json"})
    assert res.status_code == HTTP_STATUS.OK
    body = res.json()
    assert body["message"] == "Server is healthy"
    assert body["success"] is True
    assert isinstance(body["uptime"], float)
    assert body["uptime"] >= 0.0


def test_unknown_route_returns_structured_404():
    client = TestClient(app)
    res = client.get("/api/does-not-exist", headers={"Accept": "application/json"})
    assert res.status_code == HTTP_STATUS.NOT_FOUND
    body = res.json()
    assert body["success"] is False
    assert body["code"] == "404_NOT_FOUND_ERROR"
    assert "/api/does-not-exist" in body["message"]
    assert body["details"] == {
        "title": "404 Not Found Page",
        "path": "/api/does-not-exist",
        "method": "GET",
    }


def test_operational_app_errors_return_exact_status_and_optional_details():
    client = TestClient(_build_error_test_app(), raise_server_exceptions=False)
    cases = [
        ("/err/400", 400, "BAD_REQUEST_ERROR", "Invalid payload", {"field": "email"}),
        ("/err/401", 401, "UNAUTHENTICATED_ERROR", "Missing token", None),
        ("/err/403", 403, "FORBIDDEN_ERROR", "Denied", None),
        ("/err/404", 404, "NOT_FOUND_ERROR", "Tutor missing", {"id": 42}),
        ("/err/409", 409, "CONFLICT_ERROR", "Duplicate email", None),
        ("/err/429", 429, "TOO_MANY_REQUESTS_ERROR", "Slow down", None),
        ("/err/500", 500, "INTERNAL_SERVER_ERROR", "Service unavailable", None),
        ("/err/base", 400, "BASE_ERR", "Base error", None),
    ]

    for path, status, code, message, details in cases:
        res = client.get(path, headers={"Accept": "application/json"})
        assert res.status_code == status
        body = res.json()
        assert body["success"] is False
        assert body["code"] == code
        assert body["message"] == message
        if details is not None:
            assert body["details"] == details
        else:
            assert "details" not in body


def test_unhandled_500_shows_stack_in_development(monkeypatch):
    monkeypatch.setattr(
        error_handler_module,
        "config",
        Config(port=5301, node_env="development", is_development=True, is_production=False),
    )
    client = TestClient(_build_error_test_app(), raise_server_exceptions=False)
    res = client.get("/boom", headers={"Accept": "application/json"})
    assert res.status_code == HTTP_STATUS.INTERNAL_SERVER_ERROR
    body = res.json()
    assert body["success"] is False
    assert body["code"] == "INTERNAL_SERVER_ERROR"
    assert body["message"] == "Something went wrong"
    assert "Sensitive internal failure" in body["stack"]


def test_unhandled_500_hides_stack_in_production(monkeypatch):
    monkeypatch.setattr(
        error_handler_module,
        "config",
        Config(port=5301, node_env="production", is_development=False, is_production=True),
    )
    client = TestClient(_build_error_test_app(), raise_server_exceptions=False)
    res = client.get("/boom", headers={"Accept": "application/json"})
    assert res.status_code == HTTP_STATUS.INTERNAL_SERVER_ERROR
    body = res.json()
    assert body["success"] is False
    assert body["code"] == "INTERNAL_SERVER_ERROR"
    assert body["message"] == "Something went wrong"
    assert "stack" not in body
