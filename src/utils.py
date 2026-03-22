"""Shared utility functions for Career OS."""

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def get_project_root() -> Path:
    """Return the project root directory."""
    return PROJECT_ROOT


def generate_uuid() -> str:
    """Generate a new UUID4 string."""
    return str(uuid.uuid4())


def now_iso() -> str:
    """Return current UTC time as ISO 8601 string."""
    return datetime.now(timezone.utc).isoformat()


def today_iso() -> str:
    """Return current date as ISO 8601 string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def load_json(path: Path) -> dict | list:
    """Load a JSON file."""
    return json.loads(path.read_text())


def save_json(data: dict | list, path: Path, indent: int = 2) -> None:
    """Save data to a JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=indent, ensure_ascii=False) + "\n")


def get_env(key: str, required: bool = True) -> str | None:
    """Get an environment variable."""
    value = os.getenv(key)
    if required and not value:
        raise EnvironmentError(
            f"Required environment variable {key} is not set. "
            f"Check your .env file."
        )
    return value


def load_tag_canon() -> dict[str, str]:
    """Load the tag canonicalization dictionary."""
    path = PROJECT_ROOT / "data" / "tag_canon.json"
    data = load_json(path)
    # Remove $comment key
    return {k: v for k, v in data.items() if not k.startswith("$")}


def canonicalize_tag(tag: str, canon: dict[str, str] | None = None) -> str:
    """Normalize a tag to its canonical form.

    - Lowercase
    - Strip whitespace
    - Replace spaces with hyphens
    - Look up in canon dictionary
    """
    if canon is None:
        canon = load_tag_canon()

    normalized = tag.strip().lower().replace(" ", "-")
    return canon.get(normalized, normalized)


def canonicalize_tags(tags: list[str], canon: dict[str, str] | None = None) -> list[str]:
    """Normalize a list of tags, removing duplicates."""
    if canon is None:
        canon = load_tag_canon()
    seen = set()
    result = []
    for tag in tags:
        canonical = canonicalize_tag(tag, canon)
        if canonical not in seen:
            seen.add(canonical)
            result.append(canonical)
    return result


def load_persona(name: str = "default") -> dict:
    """Load a persona definition."""
    path = PROJECT_ROOT / "data" / "personas" / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"Persona not found: {name}")
    data = load_json(path)
    # Remove $comment key
    return {k: v for k, v in data.items() if not k.startswith("$")}


def load_style_guide(template_type: str = "resume") -> dict:
    """Load a style guide."""
    path = PROJECT_ROOT / "data" / "style" / template_type / "style.json"
    if not path.exists():
        raise FileNotFoundError(f"Style guide not found: {template_type}")
    data = load_json(path)
    return {k: v for k, v in data.items() if not k.startswith("$")}
