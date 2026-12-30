"""Unit tests for utility helpers: to_number, validator, string_normalizer, and send_response."""

import json
import unittest
from types import SimpleNamespace
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from server.src.constants import HTTP_STATUS
from server.src.utils import send_response, string_normalizer, to_number, validator
from server.src.utils.send_response import _accept_quality


class _StubTemplates:
    """Minimal Jinja2Templates stand-in capturing TemplateResponse arguments."""

    def __init__(self):
        self.calls: list[dict] = []

    def TemplateResponse(self, *, request, name, context, status_code):
        self.calls.append({"name": name, "context": context, "status_code": status_code})
        return Response(content=f"template:{name}", status_code=status_code, media_type="text/html")


def _make_request(accept: str | None = None, templates=None) -> Request:
    headers = [] if accept is None else [(b"accept", accept.encode("latin-1"))]
    state = SimpleNamespace()
    if templates is not None:
        state.templates = templates
    app = SimpleNamespace(state=state)
    return Request({"type": "http", "method": "GET", "path": "/", "headers": headers, "app": app})


class TestToNumber(unittest.TestCase):
    """Tests for TCP port parsing helper."""

    def test_parses_valid_ports_and_boundaries(self):
        self.assertEqual(to_number("1", 5301), 1)
        self.assertEqual(to_number("5301", 3000), 5301)
        self.assertEqual(to_number(" 8080 ", 3000), 8080)
        self.assertEqual(to_number("65535", 3000), 65535)

    def test_returns_fallback_for_invalid_inputs(self):
        invalid_values = ["0", "-1", "65536", "3.14", "abc", "", "   ", None, 5301]
        for value in invalid_values:
            with self.subTest(value=value):
                self.assertEqual(to_number(value, 5301), 5301)  # type: ignore[arg-type]


class TestStringNormalizer(unittest.TestCase):
    """Tests for string trimming, lowercasing, and fallback normalization."""

    def test_trims_and_lowercases_valid_strings(self):
        self.assertEqual(string_normalizer("  LOGS  ", "default"), "logs")
        self.assertEqual(string_normalizer("DeVeLoPmEnT"), "development")

    def test_normalizes_fallback_when_value_is_missing_or_blank(self):
        self.assertEqual(string_normalizer(None, "  LOGS  "), "logs")
        self.assertEqual(string_normalizer("", "DEFAULT"), "default")
        self.assertEqual(string_normalizer("   ", "FallBack"), "fallback")
        self.assertEqual(string_normalizer(123, "LOGS"), "logs")  # type: ignore[arg-type]

    def test_returns_none_or_non_string_fallback_as_is(self):
        self.assertIsNone(string_normalizer(None))
        self.assertIsNone(string_normalizer("   "))
        self.assertIsNone(string_normalizer("", None))


class TestValidator(unittest.TestCase):
    """Tests for case-insensitive allowlist validator."""

    def test_normalizes_and_matches_case_insensitively(self):
        self.assertEqual(
            validator("  DeVeLoPmEnT ", ["development", "TEST", "production"], "development", "NODE_ENV"),
            "development",
        )
        self.assertEqual(
            validator("TEST", ["development", "Test", "production"], "development", "NODE_ENV"),
            "test",
        )

    def test_returns_fallback_when_missing_or_blank(self):
        self.assertEqual(validator(None, ["a", "b"], "a", "FIELD"), "a")
        self.assertEqual(validator("", ["a", "b"], "b", "FIELD"), "b")
        self.assertEqual(validator("   ", ["a", "b"], "a", "FIELD"), "a")

    def test_raises_for_disallowed_value(self):
        with self.assertRaisesRegex(ValueError, "NODE_ENV must be one of development, production"):
            validator("staging", ["development", "production"], "development", "NODE_ENV")

    def test_raises_for_invalid_or_empty_container(self):
        with self.assertRaisesRegex(ValueError, "MODE options must be a non-empty list"):
            validator("a", [], "a", "MODE")
        with self.assertRaisesRegex(ValueError, "Container options must be a non-empty list"):
            validator("a", "not-a-list", "a", "")  # type: ignore[arg-type]


class TestSendResponse(unittest.TestCase):
    """Tests for Accept-header negotiation and response formatting."""

    def test_accept_quality_handles_specificity_and_invalid_weights(self):
        self.assertEqual(_accept_quality("text/html;q=0, */*;q=0.8", "text/html"), 0.0)
        self.assertEqual(_accept_quality("text/html;q=0, */*;q=0.8", "application/json"), 0.8)
        self.assertEqual(_accept_quality("text/html;q=bad, application/json;q=0.5", "text/html"), 0.0)
        self.assertEqual(_accept_quality("text/html;q=1.5, text/*;q=0.4", "text/html"), 0.4)
        self.assertEqual(_accept_quality("text/*;q=0.9, application/json;q=0.8", "text/html"), 0.9)

    def test_negotiates_json_vs_html_across_accept_headers(self):
        cases = [
            ("*/*", "json"),
            (None, "json"),
            ("", "json"),
            ("application/json", "json"),
            ("text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "html"),
            ("text/html, application/json;q=0.9", "html"),
            ("text/html;q=0.8, application/json;q=0.9", "json"),
            ("text/html;q=0, */*;q=0.8", "json"),
            ("text/plain", "json"),
            ("application/json, text/html", "json"),
        ]

        for accept, expected in cases:
            with self.subTest(accept=accept):
                templates = _StubTemplates()
                req = _make_request(accept=accept, templates=templates)
                response = send_response(
                    req,
                    status_code=HTTP_STATUS.CREATED,
                    view="pages/example.html",
                    data={"message": "hello"},
                    json_data={"success": True},
                )
                self.assertEqual(response.status_code, HTTP_STATUS.CREATED)
                if expected == "json":
                    self.assertIsInstance(response, JSONResponse)
                    self.assertEqual(
                        json.loads(response.body.decode()),
                        {"message": "hello", "success": True},
                    )
                    self.assertEqual(templates.calls, [])
                else:
                    self.assertEqual(response.body.decode(), "template:pages/example.html")
                    self.assertEqual(
                        templates.calls,
                        [{"name": "pages/example.html", "context": {"message": "hello"}, "status_code": 201}],
                    )

    def test_falls_back_to_json_without_view_or_templates(self):
        no_view = send_response(
            _make_request(accept="text/html", templates=_StubTemplates()),
            data={"ok": 1},
            json_data={"success": True},
        )
        self.assertIsInstance(no_view, JSONResponse)
        self.assertEqual(json.loads(no_view.body.decode()), {"ok": 1, "success": True})

        no_templates = send_response(
            _make_request(accept="text/html"),
            view="pages/home.html",
            data={"ok": 1},
        )
        self.assertIsInstance(no_templates, JSONResponse)
        self.assertEqual(json.loads(no_templates.body.decode()), {"ok": 1})

    def test_json_data_overrides_colliding_keys_from_data(self):
        response = send_response(
            _make_request(accept="application/json"),
            data={"ok": False, "extra": 1},
            json_data={"ok": True},
        )
        self.assertEqual(json.loads(response.body.decode()), {"ok": True, "extra": 1})


if __name__ == "__main__":
    unittest.main()
