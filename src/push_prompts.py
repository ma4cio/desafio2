"""Push optimized prompts back to LangSmith."""
from __future__ import annotations

from pathlib import Path
from typing import Dict

import typer
from langsmith import Client
from rich.console import Console

from utils import load_settings, read_yaml

console = Console()
app = typer.Typer(add_completion=False)


def _client_or_none(settings: Dict[str, str], project: str | None) -> Client | None:
    api_key = settings.get("LANGCHAIN_API_KEY")
    if not api_key:
        return None
    resolved_project = project or settings.get("LANGCHAIN_PROJECT") or "default"
    return Client(api_key=api_key, project=resolved_project)


@app.command()
def main(
    prompt: Path = typer.Option(Path("prompts/bug_to_user_story_v2.yml"), exists=True, help="Prompt YAML to push"),
    project: str = typer.Option(None, help="LangSmith project name"),
    namespace: str = typer.Option("bug_to_user_story", help="Namespace/prefix for the prompt"),
) -> None:
    settings = load_settings()
    prompt_payload = read_yaml(prompt)
    prompt_name = f"{settings.get('LANGCHAIN_PROJECT') or 'local'}/{prompt_payload.get('name', prompt.stem)}"

    client = _client_or_none(settings, project)
    if client:
        try:
            client.upsert_prompt(
                prompt_name=prompt_name,
                prompt=prompt_payload,
                project_name=project or settings.get("LANGCHAIN_PROJECT"),
                namespace=namespace,
            )
            console.log(f"[green]Prompt {prompt_name} pushed to LangSmith[/green]")
            return
        except Exception as exc:  # pragma: no cover - network
            console.log(f"[red]Failed to push prompt ({exc}). Falling back to local export.[/red]")

    fallback_path = Path("prompts") / f"{prompt_payload.get('name', prompt.stem)}.export.yml"
    fallback_path.write_text(prompt.read_text(encoding="utf-8"), encoding="utf-8")
    console.log(f"[yellow]Saved prompt locally at {fallback_path}[/yellow]")


if __name__ == "__main__":
    app()
