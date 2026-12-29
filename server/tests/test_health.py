"""Unit tests for the health service, router, and FastAPI app wiring."""

import json
import unittest
from types import SimpleNamespace
from starlette.requests import Request
from server.src.app import app
from server.src.constants import HTTP_STATUS
from server.src.routes.health.health_route import health_router
from server.src.services import health_service


class TestHealthEndpoint(unittest.TestCase):
    """Tests for the /health endpoint and FastAPI application wiring."""

    def test_health_service_returns_healthy_payload(self):
        req = Request(
            {
                "type": "http",
                "method": "GET",
                "path": "/health",
                "headers": [(b"accept", b"application/json")],
                "app": SimpleNamespace(state=SimpleNamespace()),
            }
        )
        response = health_service(req)
        body = json.loads(response.body.decode())

        self.assertEqual(response.status_code, HTTP_STATUS.OK)
        self.assertEqual(body["message"], "Server is healthy")
        self.assertTrue(body["success"])
        self.assertIsInstance(body["uptime"], float)
        self.assertGreaterEqual(body["uptime"], 0.0)

    def test_health_router_and_app_register_get_health(self):
        route = next((r for r in health_router.routes if getattr(r, "path", None) == "/health"), None)
        self.assertIsNotNone(route)
        self.assertIn("GET", route.methods)
        self.assertIs(route.endpoint, health_service)

        # Using OpenAPI works across both flattened and lazily-included FastAPI routers.
        paths = app.openapi()["paths"]
        self.assertIn("/health", paths)
        self.assertIn("get", paths["/health"])

    def test_registered_health_endpoint_handles_default_accept_header(self):
        route = next(r for r in health_router.routes if getattr(r, "path", None) == "/health")
        req = Request(
            {
                "type": "http",
                "method": "GET",
                "path": "/health",
                "headers": [(b"accept", b"*/*")],
                "app": app,
            }
        )
        response = route.endpoint(req)
        body = json.loads(response.body.decode())

        self.assertEqual(response.status_code, HTTP_STATUS.OK)
        self.assertEqual(body["message"], "Server is healthy")
        self.assertTrue(body["success"])
        self.assertIsInstance(body["uptime"], float)


if __name__ == "__main__":
    unittest.main()
