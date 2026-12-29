"""Case-insensitive allowlist validator for configuration and input values."""


def validator(
    entity: str | None,
    container: list[str],
    replace_missing_entity: str,
    required_entity: str,
) -> str:
    """Normalize a string value and validate it against an allowlist.

    Args:
        entity: Raw value to normalize and validate.
        container: Non-empty list of allowed option strings.
        replace_missing_entity: Default value returned when ``entity`` is empty.
        required_entity: Field name included in validation error messages.

    Returns:
        Lowercased, trimmed valid value or ``replace_missing_entity``.

    Raises:
        ValueError: If ``container`` is not a non-empty list or ``entity`` is invalid.
    """
    if not isinstance(container, list) or len(container) == 0:
        raise ValueError(f"{required_entity or 'Container'} options must be a non-empty list")

    normalized_entity = str(entity or "").strip().lower()
    normalized_container = [str(item or "").strip().lower() for item in container]

    if not normalized_entity:
        return replace_missing_entity

    if normalized_entity not in normalized_container:
        raise ValueError(f"{required_entity} must be one of {', '.join(container)}")

    return normalized_entity
