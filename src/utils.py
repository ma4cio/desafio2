"""Utility helpers shared across the prompt optimization pipeline."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict

import yaml
from dotenv import load_dotenv
from rich.console import Console

console = Console()


def load_settings(dotenv_path: str | None = None) -> Dict[str, str]:
    """Load environment variables and return the subset we care about.

    Falling back to empty strings keeps the scripts runnable in dry-run mode
    even when real credentials are not provided.
    """

    load_dotenv(dotenv_path)
    keys = [
        "LANGCHAIN_API_KEY",
        "LANGCHAIN_PROJECT",
        "OPENAI_API_KEY",
        "GOOGLE_API_KEY",
    ]
    settings = {k: os.getenv(k, "") for k in keys}
    missing = [k for k, v in settings.items() if not v]
    if missing:
        console.log(
            "[yellow]Missing environment variables detected; continuing in dry-run mode:[/yellow] "
            + ", ".join(missing)
        )
    return settings


def read_yaml(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def write_yaml(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(payload, handle, sort_keys=False, allow_unicode=True)


def ensure_file(path: Path, template: str) -> None:
    """Create *path* with *template* content if it does not exist yet."""

    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(template, encoding="utf-8")
