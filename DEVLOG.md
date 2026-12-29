# Development Log — hometeacher-py

## Milestone #1 — Core Server & Health Endpoint
**Date:** December 28, 2026

- Initialized Python / FastAPI API architecture on port `5301`.
- Added `HTTP_STATUS` constants, content-negotiated `send_response` helper (with RFC `q=` quality-weight parsing), modular routing, and `GET /health` liveness endpoint reporting monotonic uptime.

## Milestone #2 — Fail-Fast Config & Unified Error Handling
**Date:** December 29, 2026

- **Fail-Fast Configuration:** Added immutable `Config` dataclass (`frozen=True`) loading `.env` via `python-dotenv`, validating `PORT` (`1`–`65535`) with `to_number`, and enforcing allowed `NODE_ENV` values (`development`, `test`, `production`) via case-insensitive `validator`.
- **Unified `AppError` Hierarchy:** Completed `AppError` base class and 7 operational HTTP subclasses (`400`, `401`, `403`, `404`, `409`, `429`, `500`) carrying `code`, `details`, `status_code`, and `is_operational`.
- **Global Error & 404 Handlers:** Wired `AppError`, `StarletteHTTPException` (routing `404` through `not_found_middleware`), and fallback `Exception` handlers into `server/src/app.py`. Operational errors return `{ success: false, message, code, details? }` with their exact status code; unexpected errors return `500` with stack traces formatted safely via `traceback.format_exception(exc)` in development and hidden in production.
- **Documentation & Testing:** Added Google-style docstrings across `server/`, unit and FastAPI `TestClient` integration tests (`pytest`) under `server/tests/` and `tests/`, `pytest.ini`, and GitHub Actions CI in `.github/workflows/test.yml`.
