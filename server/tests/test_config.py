"""Unit tests for runtime configuration loading and validation."""

import dataclasses
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from server.src.config import config

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_config_with_env(env_overrides: dict[str, str]) -> subprocess.CompletedProcess[str]:
    """Import ``server.src.config`` in a clean subprocess with isolated env vars."""
    env = {**os.environ, **env_overrides}
    script = (
        "import dataclasses, json; "
        "from server.src.config import config; "
        "print(json.dumps(dataclasses.asdict(config)))"
    )
    return subprocess.run(
        [sys.executable, "-B", "-c", script],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )


class TestConfig(unittest.TestCase):
    """Tests for Config dataclass validation and immutability."""

    def test_config_is_frozen(self):
        with self.assertRaises(dataclasses.FrozenInstanceError):
            config.port = 9999  # type: ignore[misc]
        with self.assertRaises(dataclasses.FrozenInstanceError):
            config.node_env = "different"  # type: ignore[misc]
        with self.assertRaises(dataclasses.FrozenInstanceError):
            config.log_directory = "log_space"  # type: ignore[misc]
        with self.assertRaises(dataclasses.FrozenInstanceError):
            config.service = "other_service"  # type: ignore[misc]

    def test_parses_valid_port_and_production_node_env(self):
        result = _load_config_with_env(
            {"PORT": "8080", "NODE_ENV": "PRODUCTION", "LOG_DIRECTORY": "LOGS", "SERVICE": "HOMETEACHER"}
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.strip()),
            {
                "port": 8080,
                "node_env": "production",
                "is_development": False,
                "is_production": True,
                "log_directory": "logs",
                "service": "hometeacher",
            },
        )

    def test_falls_back_to_defaults_for_blank_values(self):
        result = _load_config_with_env({"PORT": "   ", "NODE_ENV": "", "LOG_DIRECTORY": " ", "SERVICE": " "})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.strip()),
            {
                "port": 5301,
                "node_env": "development",
                "is_development": True,
                "is_production": False,
                "log_directory": "logs",
                "service": "hometeacher",
            },
        )

    def test_test_environment_sets_both_flags_false(self):
        result = _load_config_with_env({"PORT": "5301", "NODE_ENV": "test", "LOG_DIRECTORY": "", "SERVICE": ""})
        self.assertEqual(result.returncode, 0, result.stderr)
        loaded = json.loads(result.stdout.strip())
        self.assertEqual(loaded["node_env"], "test")
        self.assertFalse(loaded["is_development"])
        self.assertFalse(loaded["is_production"])
        self.assertEqual(loaded["log_directory"], "logs")
        self.assertEqual(loaded["service"], "hometeacher")

    def test_invalid_node_env_raises_value_error(self):
        result = _load_config_with_env({"NODE_ENV": "staging"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("NODE_ENV must be one of", result.stderr)


if __name__ == "__main__":
    unittest.main()
