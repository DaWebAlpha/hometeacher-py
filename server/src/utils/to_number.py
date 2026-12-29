"""TCP port parsing helper with fallback support."""


def to_number(value: str | None, fallback: int) -> int:
    """Parse a string into a valid TCP port number (``1``–``65535``).

    Args:
        value: Raw string value (typically from ``os.getenv``).
        fallback: Default port returned when validation fails.

    Returns:
        Valid port number or ``fallback``.
    """
    if not isinstance(value, str) or not value.strip():
        return fallback

    try:
        parsed = int(value.strip())
    except ValueError:
        return fallback

    return parsed if 0 < parsed <= 65535 else fallback
