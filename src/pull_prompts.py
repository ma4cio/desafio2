"""Pull prompts from LangSmith Prompt Hub and store them locally."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import typer
from langsmith import Client
from rich.console import Console
from rich.table import Table

from utils import load_settings, read_yaml, write_yaml

console = Console()
app = typer.Typer(help="Pull prompts from LangSmith into the local prompts folder")


def _client_or_none(settings: Dict[str, str], project: str | None) -> Client | None:
    api_key = settings.get("LANGCHAIN_API_KEY")
    if not api_key:
        return None
    resolved_project = project or settings.get("LANGCHAIN_PROJECT") or "default"
    return Client(api_key=api_key, project=resolved_project)


@app.command()
def main(
    project: str = typer.Option(None, help="LangSmith project to pull prompts from"),
    output: Path = typer.Option(Path("prompts/raw_prompts.yml"), help="File to store pulled prompts"),
) -> None:
    settings = load_settings()
    client = _client_or_none(settings, project)
    payload: List[Dict[str, Any]] = []

    if client:
        console.log("Pulling prompts from LangSmith...")
        try:
            for prompt in client.list_prompts():
                payload.append(prompt.dict())
        except Exception as exc:  # pragma: no cover - depends on network
            console.log(f"[red]Failed to reach LangSmith ({exc}); falling back to local mock.[/red]")

    if not payload:
        console.log("Using local prompts as source of truth.")
        local_prompt = read_yaml(Path("prompts/bug_to_user_story_v1.yml"))
        payload.append(local_prompt)

    write_yaml(output, payload)
    table = Table(title="Pulled Prompts")
    table.add_column("#")
    table.add_column("Name")
    table.add_column("Version", justify="right")
    for idx, prompt in enumerate(payload, start=1):
        table.add_row(str(idx), prompt.get("name", "unknown"), str(prompt.get("metadata", {}).get("version", "-")))
    console.print(table)


if __name__ == "__main__":
    app()
