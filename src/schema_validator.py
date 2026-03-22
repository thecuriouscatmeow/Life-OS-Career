"""JSON Schema validation for Career OS data objects."""

import json
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

from src.utils import get_project_root

SCHEMAS_DIR = get_project_root() / "schemas"

# Cache loaded schemas
_schema_cache: dict[str, dict] = {}


def _load_schema(schema_name: str) -> dict:
    """Load a JSON Schema by name (without .schema.json extension)."""
    if schema_name in _schema_cache:
        return _schema_cache[schema_name]

    path = SCHEMAS_DIR / f"{schema_name}.schema.json"
    if not path.exists():
        raise FileNotFoundError(
            f"Schema not found: {path}\n"
            f"Available schemas: {[p.stem.replace('.schema', '') for p in SCHEMAS_DIR.glob('*.schema.json')]}"
        )

    schema = json.loads(path.read_text())
    _schema_cache[schema_name] = schema
    return schema


def validate(data: dict, schema_name: str) -> list[str]:
    """Validate data against a named schema.

    Args:
        data: The data object to validate.
        schema_name: Schema name (e.g., 'achievement', 'job_application').

    Returns:
        List of human-readable error messages. Empty list if valid.
    """
    schema = _load_schema(schema_name)
    validator = Draft202012Validator(schema)

    errors = []
    for error in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        path = " → ".join(str(p) for p in error.absolute_path) or "(root)"
        errors.append(f"[{path}] {error.message}")

    return errors


def validate_or_raise(data: dict, schema_name: str) -> None:
    """Validate data and raise if invalid.

    Raises:
        ValidationError: With all validation errors concatenated.
    """
    errors = validate(data, schema_name)
    if errors:
        error_text = "\n".join(f"  - {e}" for e in errors)
        raise ValidationError(
            f"Validation failed for '{schema_name}':\n{error_text}"
        )


def is_valid(data: dict, schema_name: str) -> bool:
    """Check if data is valid against a schema."""
    return len(validate(data, schema_name)) == 0


def list_schemas() -> list[str]:
    """List available schema names."""
    return sorted(
        p.stem.replace(".schema", "")
        for p in SCHEMAS_DIR.glob("*.schema.json")
    )
