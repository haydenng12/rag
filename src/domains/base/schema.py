import re


def fields(values):
    if not isinstance(values, dict):
        raise ValueError("Expected a metadata object")
    for key, value in values.items():
        if not re.fullmatch(r"[a-z][a-z0-9_]*", key) or type(value) not in (str, int):
            raise ValueError(f"Use snake_case keys and string or integer values: {key}")
        value = str(value).strip()
        if not value:
            raise ValueError(f"Empty metadata: {key}")
        yield key, value
