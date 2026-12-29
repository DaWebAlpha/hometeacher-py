"""Comprehensive unit tests for ``server.src.config``.

Each import-time test executes in an isolated subprocess with a controlled
working directory and ``PYTHONPATH`` so ``load_dotenv()`` and module caching
never leak state across test cases.
"""

import dataclasses
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from server.src.config import Config, config

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _import_config(
    *,
    env_vars: dict[str, str | None] | None = None,
    dotenv_content: str | None = None,
) -> subprocess.CompletedProcess[str]:
    """Import ``server.src.config`` in a clean subprocess and print its values.

    Args:
        env_vars: Mapping of env var overrides; ``None`` removes the variable
            from the child process environment.
        dotenv_content: Optional ``.env`` file content written into the temp
            working directory before import.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        if dotenv_content is not None:
            (tmp_path / ".env").write_text(dotenv_content, encoding="utf-8")

        env = os.environ.copy()
        env["PYTHONPATH"] = str(PROJECT_ROOT)
        # Remove PORT/NODE_ENV first so tests explicitly control what is set.
        env.pop("PORT", None)
        env.pop("NODE_ENV", None)
        for key, value in (env_vars or {}).items():
            if value is None:
                env.pop(key, None)
            else:
                env[key] = value

        script = (
            "import dataclasses, json; "
            "from server.src.config import config; "
            "print(json.dumps(dataclasses.asdict(config)))"
        )
        return subprocess.run(
            [sys.executable, "-B", "-c", script],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
        )


class TestConfigDataclass(unittest.TestCase):
    """Tests for the Config dataclass contract and immutability."""

    def test_config_instance_is_frozen_against_assignment(self):
        with self.assertRaises(dataclasses.FrozenInstanceError):
            config.port = 9999  # type: ignore[misc]

    def test_config_instance_is_frozen_against_deletion(self):
        with self.assertRaises(dataclasses.FrozenInstanceError):
            del config.node_env  # type: ignore[misc]

    def test_config_exposes_expected_fields_and_types(self):
        self.assertIsInstance(config, Config)
        self.assertIsInstance(config.port, int)
        self.assertIsInstance(config.node_env, str)
        self.assertIsInstance(config.is_development, bool)
        self.assertIsInstance(config.is_production, bool)

    def test_direct_dataclass_construction(self):
        custom = Config(port=4000, node_env="test", is_development=False, is_production=False)
        self.assertEqual(custom.port, 4000)
        self.assertEqual(custom.node_env, "test")
        self.assertFalse(custom.is_development)
        self.assertFalse(custom.is_production)


class TestConfigHappyPaths(unittest.TestCase):
    """Happy-path environment parsing and flag derivation."""

    def test_development_environment(self):
        result = _import_config(env_vars={"PORT": "5301", "NODE_ENV": "development"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.strip()),
            {
                "port": 5301,
                "node_env": "development",
                "is_development": True,
                "is_production": False,
            },
        )

    def test_test_environment(self):
        result = _import_config(env_vars={"PORT": "3000", "NODE_ENV": "test"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.strip()),
            {
                "port": 3000,
                "node_env": "test",
                "is_development": False,
                "is_production": False,
            },
        )

    def test_production_environment(self):
        result = _import_config(env_vars={"PORT": "8080", "NODE_ENV": "production"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.strip()),
            {
                "port": 8080,
                "node_env": "production",
                "is_development": False,
                "is_production": True,
            },
        )

    def test_normalizes_whitespace_and_casing(self):
        result = _import_config(env_vars={"PORT": "  8443  ", "NODE_ENV": "  PrOdUcTiOn  "})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.strip()),
            {
                "port": 8443,
                "node_env": "production",
                "is_development": False,
                "is_production": True,
            },
        )

    def test_loads_values_from_dotenv_file(self):
        result = _import_config(dotenv_content="PORT=6100\nNODE_ENV=test\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.strip()),
            {
                "port": 6100,
                "node_env": "test",
                "is_development": False,
                "is_production": False,
            },
        )

    def test_process_env_overrides_dotenv_file(self):
        result = _import_config(
            env_vars={"PORT": "7200", "NODE_ENV": "production"},
            dotenv_content="PORT=6100\nNODE_ENV=development\n",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.strip()),
            {
                "port": 7200,
                "node_env": "production",
                "is_development": False,
                "is_production": True,
            },
        )


class TestConfigMissingAndInvalidInputs(unittest.TestCase):
    """Fallback and fail-fast validation for missing or invalid env vars."""

    def test_defaults_when_env_vars_and_dotenv_are_missing(self):
        result = _import_config()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.strip()),
            {
                "port": 5301,
                "node_env": "development",
                "is_development": True,
                "is_production": False,
            },
        )

    def test_defaults_for_empty_and_whitespace_values(self):
        for port_val, env_val in [("", ""), ("   ", "   ")]:
            with self.subTest(port_val=port_val, env_val=env_val):
                result = _import_config(env_vars={"PORT": port_val, "NODE_ENV": env_val})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    json.loads(result.stdout.strip()),
                    {
                        "port": 5301,
                        "node_env": "development",
                        "is_development": True,
                        "is_production": False,
                    },
                )

    def test_invalid_port_strings_fall_back_to_5301(self):
        for raw_port in ["abc", "5301px", "5301.5", "NaN", "true"]:
            with self.subTest(raw_port=raw_port):
                result = _import_config(env_vars={"PORT": raw_port, "NODE_ENV": "development"})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout.strip())["port"], 5301)

    def test_invalid_node_env_fails_fast_with_value_error(self):
        for bad_env in ["staging", "dev", "prod", "local"]:
            with self.subTest(bad_env=bad_env):
                result = _import_config(env_vars={"NODE_ENV": bad_env})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("ValueError", result.stderr)
                self.assertIn("NODE_ENV must be one of development, test, production", result.stderr)


class TestConfigPortBoundaries(unittest.TestCase):
    """Boundary checks for TCP port parsing in config."""

    def test_accepts_min_max_and_leading_zero_ports(self):
        for raw_port, expected in [("1", 1), ("0080", 80), ("65535", 65535)]:
            with self.subTest(raw_port=raw_port):
                result = _import_config(env_vars={"PORT": raw_port})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout.strip())["port"], expected)

    def test_rejects_out_of_range_ports_with_fallback(self):
        for raw_port in ["0", "-1", "-5301", "65536", "999999"]:
            with self.subTest(raw_port=raw_port):
                result = _import_config(env_vars={"PORT": raw_port})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout.strip())["port"], 5301)


if __name__ == "__main__":
    unittest.main()
