"""Unit tests for structured loggers, SENSITIVE_FIELDS redaction, and rotating files."""

import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _run_logger_script(env_overrides: dict[str, str], script_body: str) -> subprocess.CompletedProcess[str]:
    """Execute logger code in an isolated subprocess with custom env vars."""
    full_script = (
        "import json, logging; "
        "from server.src.logger import system_logger, audit_logger, access_logger, loggers; "
        f"{script_body}"
    )
    return subprocess.run(
        [sys.executable, "-B", "-c", full_script],
        cwd=PROJECT_ROOT,
        env={**os.environ, **env_overrides},
        capture_output=True,
        text=True,
    )


class TestStructLogger(unittest.TestCase):
    """Tests for system_logger, audit_logger, access_logger, and redaction."""

    def test_exports_all_three_loggers_and_bundle(self):
        from server.src.logger import access_logger, audit_logger, loggers, system_logger

        self.assertTrue(callable(system_logger.info))
        self.assertTrue(callable(audit_logger.info))
        self.assertTrue(callable(access_logger.info))
        self.assertEqual(
            list(loggers.keys()),
            ["system_logger", "audit_logger", "access_logger"],
        )

    def test_uses_silent_level_in_test_and_info_in_production(self):
        with tempfile.TemporaryDirectory() as test_dir:
            res_test = _run_logger_script(
                {"NODE_ENV": "test", "LOG_DIRECTORY": test_dir},
                "print(json.dumps({"
                "'system': logging.getLogger('hometeacher.system').level, "
                "'audit': logging.getLogger('hometeacher.audit').level, "
                "'access': logging.getLogger('hometeacher.access').level"
                "}))",
            )
            self.assertEqual(res_test.returncode, 0, res_test.stderr)
            levels = json.loads(res_test.stdout.strip().splitlines()[-1])
            self.assertEqual(
                levels,
                {
                    "system": logging.CRITICAL + 10,
                    "audit": logging.CRITICAL + 10,
                    "access": logging.CRITICAL + 10,
                },
            )

        with tempfile.TemporaryDirectory() as prod_dir:
            res_prod = _run_logger_script(
                {"NODE_ENV": "production", "LOG_DIRECTORY": prod_dir},
                "print(json.dumps({"
                "'system': logging.getLogger('hometeacher.system').level, "
                "'audit': logging.getLogger('hometeacher.audit').level, "
                "'access': logging.getLogger('hometeacher.access').level"
                "}))",
            )
            self.assertEqual(res_prod.returncode, 0, res_prod.stderr)
            levels = json.loads(res_prod.stdout.strip().splitlines()[-1])
            self.assertEqual(
                levels,
                {
                    "system": logging.INFO,
                    "audit": logging.INFO,
                    "access": logging.INFO,
                },
            )

    def test_writes_pino_compatible_json_schema_to_rotating_file(self):
        with tempfile.TemporaryDirectory() as log_dir:
            res = _run_logger_script(
                {"NODE_ENV": "production", "LOG_DIRECTORY": log_dir, "SERVICE": "HomeTeacher"},
                "system_logger.info('Server started', event_type='startup')",
            )
            self.assertEqual(res.returncode, 0, res.stderr)

            info_file = Path(log_dir) / "system" / "app-info.json"
            self.assertTrue(info_file.exists())

            entry = json.loads(info_file.read_text(encoding="utf-8").strip().splitlines()[-1])
            self.assertEqual(entry["service"], "hometeacher")
            self.assertEqual(entry["environment"], "production")
            self.assertEqual(entry["level_label"], "info")
            self.assertEqual(entry["msg"], "Server started")
            self.assertEqual(entry["event_type"], "startup")
            self.assertIn("time", entry)

    def test_redacts_and_removes_sensitive_fields_recursively(self):
        with tempfile.TemporaryDirectory() as log_dir:
            res = _run_logger_script(
                {"NODE_ENV": "production", "LOG_DIRECTORY": log_dir},
                "audit_logger.info("
                "'User login attempt', "
                "email='tutor@hometeacher.com', "
                "password='PlainTextPassword123', "
                "token='jwt-secret-token', "
                "user={'name': 'Kwame', 'password': 'NestedPassword!', 'apiKey': 'sk-live-999'}, "
                "body={'role': 'tutor', 'password': 'BodyPassword!'}, "
                "headers={'authorization': 'Bearer secret-jwt', 'cookie': 'session=abc123'}"
                ")",
            )
            self.assertEqual(res.returncode, 0, res.stderr)

            audit_file = Path(log_dir) / "audit" / "app-audit.json"
            self.assertTrue(audit_file.exists())

            entry = json.loads(audit_file.read_text(encoding="utf-8").strip().splitlines()[-1])

            # Safe fields remain intact
            self.assertEqual(entry["email"], "tutor@hometeacher.com")
            self.assertEqual(entry["user"]["name"], "Kwame")
            self.assertEqual(entry["body"]["role"], "tutor")

            # Sensitive fields are completely removed
            self.assertNotIn("password", entry)
            self.assertNotIn("token", entry)
            self.assertNotIn("password", entry["user"])
            self.assertNotIn("apiKey", entry["user"])
            self.assertNotIn("password", entry["body"])
            self.assertNotIn("authorization", entry["headers"])
            self.assertNotIn("cookie", entry["headers"])

    def test_routes_errors_to_both_app_info_and_app_error_files(self):
        with tempfile.TemporaryDirectory() as log_dir:
            res = _run_logger_script(
                {"NODE_ENV": "production", "LOG_DIRECTORY": log_dir},
                "system_logger.error('Database connection failed', code='DB_TIMEOUT')",
            )
            self.assertEqual(res.returncode, 0, res.stderr)

            info_file = Path(log_dir) / "system" / "app-info.json"
            error_file = Path(log_dir) / "system" / "app-error.json"
            self.assertTrue(info_file.exists())
            self.assertTrue(error_file.exists())

            error_entry = json.loads(error_file.read_text(encoding="utf-8").strip().splitlines()[-1])
            self.assertEqual(error_entry["level_label"], "error")
            self.assertEqual(error_entry["code"], "DB_TIMEOUT")
            self.assertEqual(error_entry["msg"], "Database connection failed")


if __name__ == "__main__":
    unittest.main()
