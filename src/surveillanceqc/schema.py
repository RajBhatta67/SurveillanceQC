"""Strict, dependency-free TOML schema loading for repeatable audits."""

import tomllib
from dataclasses import fields
from pathlib import Path

from .checks import Config


def load_schema(path: Path) -> dict:
    """Check types here. Validate relationships after merging CLI overrides."""
    with path.open("rb") as source:
        values = tomllib.load(source)
    allowed = {field.name for field in fields(Config)}
    unknown = values.keys() - allowed
    if unknown:
        raise ValueError("Unknown schema field(s): " + ", ".join(sorted(unknown)))
    sequences = {"counts", "key_columns", "missing_tokens"}
    for key, value in values.items():
        if key == "missing_by_column":
            if not isinstance(value, dict) or any(
                not isinstance(tokens, list) or not all(isinstance(t, str) for t in tokens)
                for tokens in value.values()
            ):
                raise ValueError("missing_by_column must map columns to arrays of strings")
            values[key] = {name: tuple(tokens) for name, tokens in value.items()}
        elif key in sequences:
            if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
                raise ValueError(f"Schema {key} must be an array of strings")
            values[key] = tuple(value)
        elif not isinstance(value, str):
            raise ValueError(f"Schema {key} must be a string")
    return values
