from __future__ import annotations

from pathlib import Path

import pytest

from skill_loader import Skill, load_skills


REPO_ROOT = Path(__file__).resolve().parent.parent


def test_skills_directory_exists():
    assert (REPO_ROOT / ".claude" / "skills").is_dir(), (
        "Claude Code expects skills under .claude/skills/ — directory is missing"
    )


def test_load_skills_returns_at_least_one_skill():
    skills = load_skills(REPO_ROOT)
    assert len(skills) >= 1


def test_each_loaded_entry_is_a_skill_with_required_fields():
    for skill in load_skills(REPO_ROOT):
        assert isinstance(skill, Skill)
        assert skill.name
        assert skill.description


def test_greet_skill_stub_is_registered():
    names = {s.name for s in load_skills(REPO_ROOT)}
    assert "greet" in names


def test_greet_skill_description_mentions_a_trigger_phrase():
    by_name = {s.name: s for s in load_skills(REPO_ROOT)}
    greet = by_name["greet"]
    text = greet.description.lower()
    assert "greet" in text or "hello" in text


def test_welcome_skill_stub_is_registered():
    names = {s.name for s in load_skills(REPO_ROOT)}
    assert "welcome" in names


def test_welcome_skill_description_overlaps_greet_vocabulary():
    by_name = {s.name: s for s in load_skills(REPO_ROOT)}
    welcome = by_name["welcome"].description.lower()
    assert "hello" in welcome
    assert "greet" in welcome
    assert "open" in welcome


def test_skill_loader_returns_empty_list_when_no_skills_dir(tmp_path):
    assert load_skills(tmp_path) == []


def test_skill_loader_rejects_manifest_without_frontmatter(tmp_path):
    bad = tmp_path / ".claude" / "skills" / "broken"
    bad.mkdir(parents=True)
    (bad / "SKILL.md").write_text("no frontmatter here\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_skills(tmp_path)
