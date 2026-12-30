def string_normalizer(
    value: str | None,
    value_to_replace: str | None = None,
) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return (
            value_to_replace.strip().lower()
            if isinstance(value_to_replace, str)
            else value_to_replace
        )
    return value.strip().lower()
