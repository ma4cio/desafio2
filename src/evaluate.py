"""Evaluate optimized prompts against the curated dataset."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

import typer
import json
from rich.console import Console
from rich.table import Table

try:  # Optional imports for online evaluation
    from langchain_openai import ChatOpenAI
except Exception:  # pragma: no cover
    ChatOpenAI = None  # type: ignore

try:
    from langchain_google_genai import ChatGoogleGenerativeAI
except Exception:  # pragma: no cover
    ChatGoogleGenerativeAI = None  # type: ignore

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage

from dataset import BugExample, load_dataset
from metrics import MetricResult, aggregate, evaluate_text
from utils import load_settings, read_yaml

console = Console()
app = typer.Typer()


@dataclass
class RunResult:
    bug_id: str
    text: str
    metrics: List[MetricResult]


class PromptRunner:
    def __init__(
        self,
        prompt_path: Path,
        settings: dict,
        model: str,
        provider: str,
        offline: bool,
    ) -> None:
        self.prompt_payload = read_yaml(prompt_path)
        self.settings = settings
        self.model = model
        self.provider = provider
        self.offline = offline
        self.prompt = self._build_prompt()
        self.llm = None if offline else self._build_llm()

    def _build_prompt(self) -> ChatPromptTemplate:
        system = self.prompt_payload.get("system_prompt", "You are a helpful PM.")
        format_hint = self.prompt_payload.get("format", "User Story:\nContext:")
        return ChatPromptTemplate.from_messages(
            [
                ("system", system + "\nRequired format:\n" + format_hint),
                ("human", "Bug Report:\n{bug_report}"),
            ]
        )

    def _build_llm(self):  # pragma: no cover - depends on external services
        if self.provider == "openai" and ChatOpenAI and self.settings.get("OPENAI_API_KEY"):
            return ChatOpenAI(model=self.model, temperature=0.2)
        if self.provider == "gemini" and ChatGoogleGenerativeAI and self.settings.get("GOOGLE_API_KEY"):
            return ChatGoogleGenerativeAI(model=self.model, temperature=0.2)
        console.log("[yellow]Falling back to offline generation because no LLM credentials available.[/yellow]")
        self.offline = True
        return None

    def generate(self, bug: BugExample) -> str:
        if self.llm is None:
            return self._offline_stub(bug)
        bug_report = f"Title: {bug.title}\nDetails: {bug.details}\nSeverity: {bug.severity}\nPlatforms: {', '.join(bug.platforms)}"
        chain = self.prompt | self.llm  # type: ignore[operator]
        result = chain.invoke({"bug_report": bug_report})
        return result.content  # type: ignore[return-value]

    def _offline_stub(self, bug: BugExample) -> str:
        context_points = [
            f"- Severity: {bug.severity}",
            f"- Platforms: {', '.join(bug.platforms)}",
            f"- Complexity: {bug.complexity}",
        ]
        acceptance = [
            "1. GIVEN the bug WHEN reproduced THEN the fix prevents regression",
            "2. GIVEN monitoring WHEN deployed THEN alerts fire on failure",
            "3. GIVEN QA WHEN test cases run THEN results stay green",
        ]
        release_notes = [
            "- Patched core logic and added regression coverage",
            "- Added telemetry dashboards",
            "- Communicated to stakeholders via status page",
        ]
        return "\n".join(
            [
                "User Story:",
                f"As a user impacted by {bug.title.lower()} I want the issue resolved so that workflows stay unblocked.",
                "Context:",
                *context_points,
                "Acceptance Criteria:",
                *acceptance,
                "Release Notes:",
                *release_notes,
            ]
        )


def evaluate_prompt(runner: PromptRunner, dataset: List[BugExample]) -> List[RunResult]:
    runs: List[RunResult] = []
    for item in dataset:
        text = runner.generate(item)
        metrics = evaluate_text(text)
        runs.append(RunResult(item.identifier, text, metrics))
    return runs


@app.command()
def main(
    prompt_path: Path = typer.Option(Path("prompts/bug_to_user_story_v2.yml"), exists=True),
    model: str = typer.Option("gpt-4o-mini", help="LLM model name"),
    provider: str = typer.Option("openai", help="Provider: openai or gemini"),
    offline: bool = typer.Option(False, help="Force offline deterministic generation"),
    export: Path = typer.Option(Path("artifacts/evaluation.json"), help="Where to store run results"),
) -> None:
    settings = load_settings()
    runner = PromptRunner(prompt_path, settings, model, provider, offline)
    dataset = load_dataset()
    runs = evaluate_prompt(runner, dataset)

    table = Table(title="Prompt Evaluation Results")
    table.add_column("Bug")
    table.add_column("Tone")
    table.add_column("AC")
    table.add_column("Format")
    table.add_column("Complete")
    table.add_column("Avg")

    export.parent.mkdir(parents=True, exist_ok=True)
    serializable = []

    for run in runs:
        avg = aggregate(run.metrics)
        table.add_row(
            run.bug_id,
            f"{run.metrics[0].score:.2f}",
            f"{run.metrics[1].score:.2f}",
            f"{run.metrics[2].score:.2f}",
            f"{run.metrics[3].score:.2f}",
            f"{avg:.2f}",
        )
        serializable.append(
            {
                "bug_id": run.bug_id,
                "output": run.text,
                "metrics": {metric.name: metric.score for metric in run.metrics},
                "average": avg,
            }
        )

    console.print(table)
    export.write_text(json.dumps(serializable, indent=2), encoding="utf-8")
    console.log(f"Saved evaluation details to {export}")


if __name__ == "__main__":
    app()
