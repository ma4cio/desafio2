"""Custom evaluation metrics for optimized prompts."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, List

_SECTION_HEADERS = (
    "user story",
    "context",
    "acceptance criteria",
    "release notes",
)


@dataclass(slots=True)
class MetricResult:
    name: str
    score: float
    rationale: str


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, round(value, 3)))


def tone_score(text: str) -> MetricResult:
    calm_terms = len(re.findall(r"\b(?:ensure|monitor|mitigate|stabilize|guard)\b", text.lower()))
    risk_terms = len(re.findall(r"\b(?:panic|urgent|chaos|broken)\b", text.lower()))
    score = (calm_terms + 1) / (calm_terms + risk_terms + 1)
    return MetricResult("Tone Score", _clamp(score), "Calm vs. alarmist vocabulary balance")


def acceptance_criteria_score(text: str) -> MetricResult:
    matches = re.findall(r"^\s*(\d+)\.", text, flags=re.MULTILINE)
    unique_steps = len(set(matches))
    score = min(unique_steps / 3, 1.0)
    return MetricResult("Acceptance Criteria Score", _clamp(score), "Must list ≥3 numbered criteria")


def user_story_format_score(text: str) -> MetricResult:
    pattern = re.compile(r"As a .* I want .* so that .*", re.IGNORECASE)
    score = 1.0 if pattern.search(text) else 0.4
    return MetricResult("User Story Format Score", _clamp(score), "Checks INVEST-style sentence")


def completeness_score(text: str) -> MetricResult:
    hits = sum(1 for header in _SECTION_HEADERS if header in text.lower())
    score = hits / len(_SECTION_HEADERS)
    return MetricResult("Completeness Score", _clamp(score), "All required sections present")


def evaluate_text(text: str) -> List[MetricResult]:
    metrics = [tone_score(text), acceptance_criteria_score(text), user_story_format_score(text), completeness_score(text)]
    return metrics


def aggregate(metrics: Iterable[MetricResult]) -> float:
    values = [metric.score for metric in metrics]
    return _clamp(sum(values) / len(values))
