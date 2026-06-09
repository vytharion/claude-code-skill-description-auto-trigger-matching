from __future__ import annotations

from pathlib import Path

import pytest

from description_checklist import (
    ACTION_VERBS,
    BUZZWORDS,
    MIN_ACTION_VERBS,
    MIN_CONTENT_KEYWORDS,
    META_SCOPE_TERMS,
    SCOPE_QUALIFIERS,
    TRIGGER_PHRASES,
    ChecklistResult,
    evaluate_all,
    evaluate_description,
    format_checklist_report,
)
from sample_prompts import ANTI_PATTERN_SKILL_NAMES
from skill_loader import Skill, load_skills


REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def skills():
    return load_skills(REPO_ROOT)


@pytest.fixture(scope="module")
def skills_by_name(skills):
    return {s.name: s for s in skills}


def _fake_skill(name: str, description: str) -> Skill:
    return Skill(
        name=name,
        description=description,
        body="",
        path=Path("/tmp/none"),
    )


def test_greet_skill_passes_the_checklist(skills_by_name):
    result = evaluate_description(skills_by_name["greet"])
    assert result.passed, f"greet should pass; issues: {result.issues!r}"
    assert result.issues == ()


def test_welcome_skill_passes_the_checklist(skills_by_name):
    result = evaluate_description(skills_by_name["welcome"])
    assert result.passed, f"welcome should pass; issues: {result.issues!r}"
    assert result.issues == ()


@pytest.mark.parametrize("name", sorted(ANTI_PATTERN_SKILL_NAMES))
def test_anti_pattern_skills_fail_the_checklist(name, skills_by_name):
    result = evaluate_description(skills_by_name[name])
    assert not result.passed
    assert result.issues, f"{name!r} should report at least one issue"


def test_vague_helper_flagged_for_meta_scope_terms(skills_by_name):
    result = evaluate_description(skills_by_name["vague_helper"])
    assert any("meta-scope" in issue for issue in result.issues)


def test_broad_handler_flagged_for_meta_scope_terms(skills_by_name):
    result = evaluate_description(skills_by_name["broad_handler"])
    assert any("meta-scope" in issue for issue in result.issues)


def test_buzzword_skill_flagged_for_buzzwords(skills_by_name):
    result = evaluate_description(skills_by_name["buzzword_skill"])
    assert any("buzzword" in issue for issue in result.issues)


@pytest.mark.parametrize("name", sorted(ANTI_PATTERN_SKILL_NAMES))
def test_anti_patterns_lack_action_verbs(name, skills_by_name):
    result = evaluate_description(skills_by_name[name])
    assert any("action verb" in issue for issue in result.issues), (
        f"{name!r} issues did not flag action-verb gap: {result.issues!r}"
    )


@pytest.mark.parametrize("name", sorted(ANTI_PATTERN_SKILL_NAMES))
def test_anti_patterns_lack_trigger_phrase(name, skills_by_name):
    result = evaluate_description(skills_by_name[name])
    assert any("trigger phrase" in issue for issue in result.issues)


@pytest.mark.parametrize("name", sorted(ANTI_PATTERN_SKILL_NAMES))
def test_anti_patterns_lack_scope_qualifier(name, skills_by_name):
    result = evaluate_description(skills_by_name[name])
    assert any("scope qualifier" in issue for issue in result.issues)


def test_evaluate_all_returns_one_result_per_loaded_skill(skills):
    results = evaluate_all(skills)
    assert set(results.keys()) == {s.name for s in skills}
    assert all(isinstance(r, ChecklistResult) for r in results.values())


def test_format_report_renders_pass_and_fail_rows(skills):
    rendered = format_checklist_report(evaluate_all(skills))
    assert "pass" in rendered
    assert "fail" in rendered
    for s in skills:
        assert s.name in rendered


def test_polished_skill_set_distinguishes_real_skills_from_anti_patterns(skills):
    results = evaluate_all(skills)
    passing = {name for name, r in results.items() if r.passed}
    failing = {name for name, r in results.items() if not r.passed}
    assert passing == {"greet", "welcome"}
    assert failing == set(ANTI_PATTERN_SKILL_NAMES)


def test_action_verbs_constant_covers_real_skill_vocabulary():
    for verb in ("send", "drop", "reply", "greet", "onboard", "welcome", "post"):
        assert verb in ACTION_VERBS


def test_buzzwords_constant_covers_buzzword_skill_vocabulary():
    for word in ("intelligent", "smart", "advanced", "leveraging", "cutting", "edge"):
        assert word in BUZZWORDS


def test_meta_scope_terms_constant_covers_anti_pattern_vocabulary():
    for term in ("kind", "situations", "contexts", "things", "handles", "purpose", "general"):
        assert term in META_SCOPE_TERMS


def test_trigger_phrases_constant_includes_canonical_use_when():
    assert "use when" in TRIGGER_PHRASES


def test_scope_qualifiers_constant_includes_both_reserved_and_skip_forms():
    assert "reserved for" in SCOPE_QUALIFIERS
    assert "skip if" in SCOPE_QUALIFIERS


def test_passing_result_has_empty_issues_tuple(skills_by_name):
    result = evaluate_description(skills_by_name["greet"])
    assert result.passed
    assert isinstance(result.issues, tuple)
    assert result.issues == ()


def test_failing_result_has_unique_issues(skills_by_name):
    result = evaluate_description(skills_by_name["broad_handler"])
    assert len(result.issues) == len(set(result.issues))


def test_synthetic_minimal_polished_description_passes():
    skill = _fake_skill(
        "ship_release",
        "Ship a release artifact to the registry. Use when the user wants to "
        "ship a build, post a release, or drop a tagged binary. "
        "Reserved for tagged versions only.",
    )
    result = evaluate_description(skill)
    assert result.passed, f"synthetic skill should pass; issues: {result.issues!r}"


def test_synthetic_description_missing_scope_qualifier_fails():
    skill = _fake_skill(
        "ship_release",
        "Ship a release artifact. Use when the user wants to ship a build, "
        "post a release, or drop a tagged binary.",
    )
    result = evaluate_description(skill)
    assert not result.passed
    assert any("scope qualifier" in issue for issue in result.issues)


def test_synthetic_description_missing_trigger_phrase_fails():
    skill = _fake_skill(
        "ship_release",
        "Ship a release artifact. Post a release or drop a tagged binary. "
        "Reserved for tagged versions only.",
    )
    result = evaluate_description(skill)
    assert not result.passed
    assert any("trigger phrase" in issue for issue in result.issues)


def test_synthetic_description_with_only_one_action_verb_fails():
    skill = _fake_skill(
        "ship_release",
        "Ship a release artifact. Use when the user wants the build. "
        "Reserved for tagged versions only.",
    )
    result = evaluate_description(skill)
    assert not result.passed
    assert any("action verb" in issue for issue in result.issues)


def test_min_thresholds_are_positive_integers():
    assert isinstance(MIN_ACTION_VERBS, int) and MIN_ACTION_VERBS >= 1
    assert isinstance(MIN_CONTENT_KEYWORDS, int) and MIN_CONTENT_KEYWORDS >= 1


def test_checklist_constants_are_immutable():
    assert isinstance(ACTION_VERBS, frozenset)
    assert isinstance(BUZZWORDS, frozenset)
    assert isinstance(META_SCOPE_TERMS, frozenset)
    assert isinstance(TRIGGER_PHRASES, tuple)
    assert isinstance(SCOPE_QUALIFIERS, tuple)
