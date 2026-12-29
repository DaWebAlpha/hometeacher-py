"""Unit tests for AppError and all operational exception subclasses."""

import unittest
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

ERROR_CASES = [
    (AppError, HTTP_STATUS.INTERNAL_SERVER_ERROR, "INTERNAL_SERVER_ERROR", "Internal Server Error"),
    (BadRequestError, HTTP_STATUS.BAD_REQUEST, "BAD_REQUEST_ERROR", "Bad Request Error"),
    (UnauthenticatedError, HTTP_STATUS.UNAUTHENTICATED, "UNAUTHENTICATED_ERROR", "Unauthenticated Error"),
    (ForbiddenError, HTTP_STATUS.FORBIDDEN, "FORBIDDEN_ERROR", "Forbidden Error"),
    (NotFoundError, HTTP_STATUS.NOT_FOUND, "NOT_FOUND_ERROR", "Not Found Error"),
    (ConflictError, HTTP_STATUS.CONFLICT, "CONFLICT_ERROR", "Conflict Error"),
    (TooManyRequestsError, HTTP_STATUS.TOO_MANY_REQUESTS, "TOO_MANY_REQUESTS_ERROR", "Too Many Requests Error"),
    (InternalServerError, HTTP_STATUS.INTERNAL_SERVER_ERROR, "INTERNAL_SERVER_ERROR", "Internal Server Error"),
]


class TestErrors(unittest.TestCase):
    """Tests for operational exception defaults, overrides, and inheritance."""

    def test_default_attributes_and_inheritance(self):
        for error_cls, status_code, code, message in ERROR_CASES:
            with self.subTest(error_cls=error_cls.__name__):
                err = error_cls()
                self.assertIsInstance(err, Exception)
                self.assertIsInstance(err, AppError)
                self.assertIsInstance(err, error_cls)
                self.assertEqual(err.message, message)
                self.assertEqual(str(err), message)
                self.assertEqual(err.code, code)
                self.assertEqual(err.status_code, status_code)
                self.assertIsNone(err.details)
                self.assertTrue(err.is_operational)

    def test_custom_message_code_and_details(self):
        details = {"field": "email"}
        for error_cls, status_code, _, _ in ERROR_CASES:
            with self.subTest(error_cls=error_cls.__name__):
                err = error_cls(message="Custom failure", code="CUSTOM_CODE", details=details)
                self.assertEqual(err.message, "Custom failure")
                self.assertEqual(str(err), "Custom failure")
                self.assertEqual(err.code, "CUSTOM_CODE")
                self.assertEqual(err.details, details)
                self.assertEqual(err.status_code, status_code)

    def test_app_error_accepts_custom_status_code(self):
        err = AppError(message="Conflict", code="CUSTOM_409", status_code=HTTP_STATUS.CONFLICT)
        self.assertEqual(err.status_code, HTTP_STATUS.CONFLICT)


if __name__ == "__main__":
    unittest.main()
