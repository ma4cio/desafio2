import re
from pathlib import Path

import yaml

PROMPT_PATH = Path("prompts/bug_to_user_story_v2.yml")

def load_prompt():
    with PROMPT_PATH.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def test_prompt_has_system_prompt():
    prompt = load_prompt()
    assert prompt.get("system_prompt"), "system_prompt must exist"


def test_prompt_has_role_definition():
    system = load_prompt()["system_prompt"]
    assert "You are" in system or "Tu es" in system, "system prompt must define a role"


def test_prompt_mentions_format():
    prompt = load_prompt()
    fmt = prompt.get("format", "")
    for section in ("User Story", "Context", "Acceptance Criteria", "Release Notes"):
        assert section in fmt, f"Format must mention {section}"


def test_prompt_has_few_shot_examples():
    prompt = load_prompt()
    examples = prompt.get("examples", [])
    assert len(examples) >= 2
    for example in examples:
        assert "input" in example and "output" in example


def test_prompt_no_todos():
    text = PROMPT_PATH.read_text(encoding="utf-8")
    forbidden = re.compile(r"TODO|TBD|FIXME", re.IGNORECASE)
    assert not forbidden.search(text), "Prompt cannot contain placeholders"


def test_minimum_techniques():
    prompt = load_prompt()
    techniques = prompt.get("metadata", {}).get("techniques", [])
    assert len(techniques) >= 3, "Need at least three documented techniques"
