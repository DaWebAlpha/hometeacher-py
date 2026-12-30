"""Immutable list of sensitive keys and paths redacted from structured logs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SensitiveFields:
    """Frozen container of sensitive field patterns for log redaction."""

    fields: tuple[str, ...] = (
        # --- Authentication & Credentials ---
        "password",
        "passwords",
        "*.password",
        "*.body.password",
        "req.body.password",
        "pin",
        "*.pin",
        "*.body.pin",
        "passcode",
        "secret",
        "*.secret",
        "*.body.secret",
        "secretKey",
        "*.secretKey",
        "client_secret",
        "clientSecret",
        "mongoUri",
        "mongo_uri",
        # --- Tokens & API Keys ---
        "token",
        "*.token",
        "*.body.token",
        "accessToken",
        "access_token",
        "*.accessToken",
        "*.access_token",
        "refreshToken",
        "refresh_token",
        "*.refreshToken",
        "*.refresh_token",
        "apiKey",
        "apikey",
        "api_key",
        "*.apiKey",
        "*.api_key",
        "bearer",
        # --- Cookies & Session State ---
        "cookie",
        "cookies",
        "*.cookie",
        "*.cookies",
        "accessCookie",
        "refreshCookie",
        "session",
        "sessionId",
        "session_id",
        # --- HTTP Protocols & Header Paths ---
        "authorization",
        "*.authorization",
        "headers.cookie",
        "headers.authorization",
        "headers.x-api-key",
        "request.headers.cookie",
        "request.headers.cookies",
        "request.headers.authorization",
        "req.headers.authorization",
        "req.headers.cookie",
        # --- Financial & Payment Information (PCI-DSS compliance) ---
        "card",
        "cardNumber",
        "card_number",
        "*.cardNumber",
        "*.card_number",
        "*.body.cardNumber",
        "ccv",
        "cvv",
        "*.cvv",
        "*.ccv",
        "*.body.cvv",
        "expiryMonth",
        "expiryYear",
        "bankAccount",
        "iban",
        # --- Personally Identifiable Information (PII) ---
        "ssn",
        "*.ssn",
        "socialSecurityNumber",
        "nationalId",
        "taxId",
        # --- Database Internal Cruft (Clean up logs noise) ---
        "__v",
    )


SENSITIVE_FIELDS = SensitiveFields().fields
