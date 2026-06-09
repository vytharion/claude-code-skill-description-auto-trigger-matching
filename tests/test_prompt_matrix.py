from __future__ import annotations

from pathlib import Path

import pytest

from prompt_matrix import (
    PromptCase,
    SkillMetrics,
    build_default_matrix,
    evaluate_all,
    evaluate_skill,
    format_report,
)
from sample_prompts import (
    ANTI_PATTERN_SKILL_NAMES,
    NEGATIVE_PROMPTS,
    POSITIVE_GREET_PROMPTS,
    POSITIVE_WELCOME_PROMPTS,
)
from skill_loader import load_skills


REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def skills():
    return load_skills(REPO_ROOT)


@pytest.fixture(scope="module")
def matrix():
    return build_default_matrix()


def test_default_matrix_covers_every_known_prompt(matrix):
    prompts = {c.prompt for c in matrix}
    expected = (
        set(POSITIVE_GREET_PROMPTS)
        | set(POSITIVE_WELCOME_PROMPTS)
        | set(NEGATIVE_PROMPTS)
    )
    assert prompts == expected


def test_default_matrix_has_positive_negative_and_target_labels(matrix):
    targets = {c.expected_skill for c in matrix}
    assert "greet" in targets
    assert "welcome" in targets
    assert None in targets


def test_default_matrix_label_counts_match_source_sets(matrix):
    by_label: dict[str | None, int] = {}
    for case in matrix:
        by_label[case.expected_skill] = by_label.get(case.expected_skill, 0) + 1
    assert by_label["greet"] == len(POSITIVE_GREET_PROMPTS)
    assert by_label["welcome"] == len(POSITIVE_WELCOME_PROMPTS)
    assert by_label[None] == len(NEGATIVE_PROMPTS)


def test_greet_hits_perfect_precision_and_recall(skills, matrix):
    metrics = evaluate_skill("greet", matrix, skills)
    assert metrics.true_positives == len(POSITIVE_GREET_PROMPTS)
    assert metrics.false_positives == 0
    assert metrics.false_negatives == 0
    assert metrics.precision == 1.0
    assert metrics.recall == 1.0


def test_welcome_hits_perfect_precision_and_recall(skills, matrix):
    metrics = evaluate_skill("welcome", matrix, skills)
    assert metrics.true_positives == len(POSITIVE_WELCOME_PROMPTS)
    assert metrics.false_positives == 0
    assert metrics.false_negatives == 0
    assert metrics.precision == 1.0
    assert metrics.recall == 1.0


@pytest.mark.parametrize("anti_name", sorted(ANTI_PATTERN_SKILL_NAMES))
def test_anti_patterns_have_undefined_precision_and_recall(anti_name, skills, matrix):
    metrics = evaluate_skill(anti_name, matrix, skills)
    assert metrics.true_positives == 0
    assert metrics.false_positives == 0
    assert metrics.false_negatives == 0
    assert metrics.precision is None
    assert metrics.recall is None


def test_evaluate_all_returns_one_entry_per_loaded_skill(skills, matrix):
    report = evaluate_all(matrix, skills)
    assert set(report.keys()) == {s.name for s in skills}
    assert all(isinstance(m, SkillMetrics) for m in report.values())


def test_harness_detects_a_false_positive(skills):
    cases = (PromptCase("Say hello to my friend", expected_skill="welcome"),)
    metrics = evaluate_skill("greet", cases, skills)
    assert metrics.true_positives == 0
    assert metrics.false_positives == 1
    assert metrics.false_negatives == 0
    assert metrics.precision == 0.0
    assert metrics.recall is None


def test_harness_detects_a_false_negative(skills):
    cases = (PromptCase("Compile the Rust binary", expected_skill="greet"),)
    metrics = evaluate_skill("greet", cases, skills)
    assert metrics.true_positives == 0
    assert metrics.false_positives == 0
    assert metrics.false_negatives == 1
    assert metrics.precision is None
    assert metrics.recall == 0.0


def test_harness_detects_a_true_positive(skills):
    cases = (PromptCase("Send a quick greeting to the channel.", expected_skill="greet"),)
    metrics = evaluate_skill("greet", cases, skills)
    assert metrics.true_positives == 1
    assert metrics.precision == 1.0
    assert metrics.recall == 1.0


def test_harness_ignores_cases_that_do_not_concern_target_skill(skills):
    cases = (
        PromptCase("Compile the Rust binary", expected_skill=None),
        PromptCase("Welcome the new hire to our team.", expected_skill="welcome"),
    )
    metrics = evaluate_skill("greet", cases, skills)
    assert metrics.true_positives == 0
    assert metrics.false_positives == 0
    assert metrics.false_negatives == 0


def test_evaluate_all_summary_distinguishes_real_skills_from_anti_patterns(
    skills, matrix
):
    report = evaluate_all(matrix, skills)
    for name in ("greet", "welcome"):
        assert report[name].precision == 1.0
        assert report[name].recall == 1.0
    for name in ANTI_PATTERN_SKILL_NAMES:
        assert report[name].precision is None
        assert report[name].recall is None


def test_format_report_renders_every_skill_and_marks_undefined(skills, matrix):
    report = evaluate_all(matrix, skills)
    rendered = format_report(report)
    for name in {s.name for s in skills}:
        assert name in rendered
    assert "n/a" in rendered
    assert "1.00" in rendered


def test_evaluate_skill_with_empty_matrix_is_well_defined(skills):
    metrics = evaluate_skill("greet", (), skills)
    assert metrics.true_positives == 0
    assert metrics.false_positives == 0
    assert metrics.false_negatives == 0
    assert metrics.precision is None
    assert metrics.recall is None
