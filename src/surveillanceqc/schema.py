"""Strict, dependency-free TOML schema loading for repeatable audits."""

import tomllib
from dataclasses import fields
from pathlib import Path

from .checks import Config


def load_schema(path: Path) -> dict:
    """Return validated Config values; reject typos instead of silently ignoring them."""
    with path.open("rb") as source:
        values = tomllib.load(source)
    allowed = {field.name for field in fields(Config)}
    unknown = values.keys() - allowed
    if unknown:
        raise ValueError("Unknown schema field(s): " + ", ".join(sorted(unknown)))
    sequences = {"counts", "key_columns", "missing_tokens"}
    for key, value in values.items():
        if key in sequences:
            if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
                raise ValueError(f"Schema {key} must be an array of strings")
            values[key] = tuple(value)
        elif not isinstance(value, str):
            raise ValueError(f"Schema {key} must be a string")
    Config(**values)
    return values
