"""Unit tests for HTTP status code constants."""

import unittest
from dataclasses import FrozenInstanceError
from server.src.constants import HTTP_STATUS


class TestHttpStatus(unittest.TestCase):
    """Tests for the HTTP_STATUS constant namespace."""

    def test_expected_status_codes(self):
        self.assertEqual(HTTP_STATUS.OK, 200)
        self.assertEqual(HTTP_STATUS.CREATED, 201)
        self.assertEqual(HTTP_STATUS.BAD_REQUEST, 400)
        self.assertEqual(HTTP_STATUS.UNAUTHENTICATED, 401)
        self.assertEqual(HTTP_STATUS.FORBIDDEN, 403)
        self.assertEqual(HTTP_STATUS.NOT_FOUND, 404)
        self.assertEqual(HTTP_STATUS.CONFLICT, 409)
        self.assertEqual(HTTP_STATUS.TOO_MANY_REQUESTS, 429)
        self.assertEqual(HTTP_STATUS.INTERNAL_SERVER_ERROR, 500)

    def test_is_frozen(self):
        with self.assertRaises(FrozenInstanceError):
            HTTP_STATUS.OK = 999  # type: ignore[misc]


if __name__ == "__main__":
    unittest.main()
