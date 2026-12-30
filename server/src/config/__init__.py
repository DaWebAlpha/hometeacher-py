"""Centralized, immutable runtime configuration loaded from environment variables."""

import os
from dataclasses import dataclass
from dotenv import load_dotenv
from server.src.utils import to_number, validator, string_normalizer

load_dotenv()

PORT = os.getenv("PORT")
NODE_ENV = os.getenv("NODE_ENV")
LOG_DIRECTORY = os.getenv("LOG_DIRECTORY")
SERVICE = os.getenv("SERVICE")


@dataclass(frozen=True)
class Config:
    """Immutable application settings validated at import time.

    Attributes:
        port: TCP port the HTTP server binds to.
        node_env: Normalized runtime environment name.
        is_development: True when running in the ``development`` environment.
        is_production: True when running in the ``production`` environment.
        log_directory: Directory path where application logs are written.
        SERVICE: Name of the website 
    """

    port: int
    node_env: str
    is_development: bool
    is_production: bool
    log_directory: str
    service: str


node_env = validator(
    NODE_ENV,
    ["development", "test", "production"],
    "development",
    "NODE_ENV",
)

config = Config(
    port=to_number(PORT, 5301),
    node_env=node_env,
    is_development=node_env == "development",
    is_production=node_env == "production",
    log_directory=string_normalizer(LOG_DIRECTORY, "logs"),
    service=string_normalizer(SERVICE, "hometeacher")
)
