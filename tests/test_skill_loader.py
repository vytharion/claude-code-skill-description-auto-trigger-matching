from __future__ import annotations

from pathlib import Path

import pytest

from skill_loader import Skill, load_skills
from trigger_matcher import keywords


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


def test_step4_descriptions_no_longer_share_content_keywords():
    by_name = {s.name: s for s in load_skills(REPO_ROOT)}
    greet_kw = keywords(by_name["greet"].description)
    welcome_kw = keywords(by_name["welcome"].description)
    shared = greet_kw & welcome_kw
    assert shared == set(), (
        "step 4 refactor must strip shared content keywords; still sharing "
        f"{sorted(shared)!r}"
    )


def test_step4_greet_description_uses_action_verbs():
    by_name = {s.name: s for s in load_skills(REPO_ROOT)}
    text = by_name["greet"].description.lower()
    action_verbs = {"send", "drop", "reply", "greet"}
    present = {v for v in action_verbs if v in text}
    assert len(present) >= 3, (
        f"step 4 expects greet to lean on multiple action verbs; got {present!r}"
    )


def test_step4_greet_description_carries_a_scope_qualifier():
    by_name = {s.name: s for s in load_skills(REPO_ROOT)}
    text = by_name["greet"].description.lower()
    qualifier_markers = ("reserved", "existing contacts")
    assert any(marker in text for marker in qualifier_markers), (
        "step 4 expects greet to declare its scope explicitly (e.g. "
        "'reserved for acknowledging existing contacts')"
    )


def test_step4_welcome_description_uses_onboarding_vocabulary():
    by_name = {s.name: s for s in load_skills(REPO_ROOT)}
    text = by_name["welcome"].description.lower()
    onboarding_terms = {"onboard", "newcomer", "hire", "joined", "arrivals"}
    present = {t for t in onboarding_terms if t in text}
    assert len(present) >= 3, (
        f"step 4 expects welcome to lean on onboarding-coded vocabulary; got {present!r}"
    )


def test_step4_welcome_description_drops_greeting_collision_terms():
    by_name = {s.name: s for s in load_skills(REPO_ROOT)}
    text = by_name["welcome"].description.lower()
    collision_terms = ("hello", "greet", "friendly", "conversation")
    leaked = [t for t in collision_terms if t in text]
    assert leaked == [], (
        f"step 4 expects welcome to drop greet-coded collision terms; still has {leaked!r}"
    )


def test_skill_loader_returns_empty_list_when_no_skills_dir(tmp_path):
    assert load_skills(tmp_path) == []


def test_skill_loader_rejects_manifest_without_frontmatter(tmp_path):
    bad = tmp_path / ".claude" / "skills" / "broken"
    bad.mkdir(parents=True)
    (bad / "SKILL.md").write_text("no frontmatter here\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_skills(tmp_path)
