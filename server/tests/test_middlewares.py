"""Unit tests for not_found_middleware and error_handler_middleware."""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from starlette.requests import Request
from server.src.constants import HTTP_STATUS
from server.src.errors import BadRequestError
from server.src.middlewares.error_handler_middleware import error_handler_middleware
from server.src.middlewares.not_found_middleware import not_found_middleware

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _make_request(path: str = "/missing", method: str = "GET", accept: str = "application/json") -> Request:
    app = SimpleNamespace(state=SimpleNamespace())
    return Request(
        {
            "type": "http",
            "method": method,
            "path": path,
            "headers": [(b"accept", accept.encode("latin-1"))],
            "app": app,
        }
    )


class TestNotFoundMiddleware(unittest.TestCase):
    """Tests for the 404 Not Found fallback handler."""

    def test_returns_structured_404_response_with_request_metadata(self):
        req = _make_request(path="/api/unknown", method="POST")
        response = not_found_middleware(req)

        body = json.loads(response.body.decode())
        self.assertEqual(response.status_code, HTTP_STATUS.NOT_FOUND)
        self.assertEqual(
            body,
            {
                "title": "404_NOT_FOUND_ERROR",
                "message": "The requested resource '/api/unknown' could not be found on the server",
                "code": "404_NOT_FOUND_ERROR",
                "path": "/api/unknown",
                "method": "POST",
                "homeUrl": "/",
                "success": False,
            },
        )


class TestErrorHandlerMiddleware(unittest.TestCase):
    """Tests for the centralized exception handler."""

    def test_returns_operational_error_details_with_stack_in_development(self):
        req = _make_request()
        try:
            raise BadRequestError(message="Invalid email")
        except Exception as exc:
            response = error_handler_middleware(req, exc)

        body = json.loads(response.body.decode())
        self.assertEqual(response.status_code, HTTP_STATUS.BAD_REQUEST)
        self.assertEqual(body["code"], "BAD_REQUEST_ERROR")
        self.assertEqual(body["message"], "Invalid email")
        self.assertFalse(body["success"])
        self.assertIn("BadRequestError: Invalid email", body["stack"])

    def test_falls_back_when_operational_error_lacks_status_or_code(self):
        req = _make_request()
        err = Exception("Partial error")
        err.is_operational = True  # type: ignore[attr-defined]
        response = error_handler_middleware(req, err)

        body = json.loads(response.body.decode())
        self.assertEqual(response.status_code, HTTP_STATUS.INTERNAL_SERVER_ERROR)
        self.assertEqual(body["code"], "INTERNAL_SERVER_ERROR")
        self.assertEqual(body["message"], "Partial error")
        self.assertFalse(body["success"])

    def test_masks_non_operational_errors_behind_generic_500(self):
        req = _make_request()
        try:
            raise RuntimeError("DB password leak")
        except Exception as exc:
            response = error_handler_middleware(req, exc)

        body = json.loads(response.body.decode())
        self.assertEqual(response.status_code, HTTP_STATUS.INTERNAL_SERVER_ERROR)
        self.assertEqual(body["code"], "INTERNAL_SERVER_ERROR")
        self.assertEqual(body["message"], "Something went wrong")
        self.assertFalse(body["success"])

    def test_omits_stack_trace_in_production(self):
        script = (
            "import json; "
            "from types import SimpleNamespace; "
            "from starlette.requests import Request; "
            "from server.src.middlewares.error_handler_middleware import error_handler_middleware; "
            "req = Request({'type': 'http', 'method': 'GET', 'path': '/', "
            "'headers': [(b'accept', b'application/json')], 'app': SimpleNamespace(state=SimpleNamespace())}); "
            "res = error_handler_middleware(req, RuntimeError('boom')); "
            "print(res.body.decode())"
        )
        result = subprocess.run(
            [sys.executable, "-B", "-c", script],
            cwd=PROJECT_ROOT,
            env={**os.environ, "NODE_ENV": "production"},
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        body = json.loads(result.stdout.strip())
        self.assertNotIn("stack", body)
        self.assertEqual(body["message"], "Something went wrong")
        self.assertFalse(body["success"])


if __name__ == "__main__":
    unittest.main()
