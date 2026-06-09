from __future__ import annotations

from pathlib import Path

import pytest

from sample_prompts import NEGATIVE_PROMPTS, POSITIVE_GREET_PROMPTS
from skill_loader import load_skills
from trigger_matcher import best_match, keywords, score_prompt, tokenize


REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def skills():
    return load_skills(REPO_ROOT)


def test_tokenize_lowercases_and_splits_on_punctuation():
    assert tokenize("Say Hello, friend!") == ["say", "hello", "friend"]


def test_keywords_drops_stopwords_and_short_tokens():
    kws = keywords("Use when the user wants to say hello")
    assert "hello" in kws
    assert "say" in kws
    assert "use" not in kws
    assert "the" not in kws


def test_score_prompt_returns_one_entry_per_skill(skills):
    ranked = score_prompt("hello there", skills)
    assert len(ranked) == len(skills)


def test_score_prompt_is_sorted_descending_by_score(skills):
    ranked = score_prompt("say hello and greet warmly", skills)
    scores = [m.score for m in ranked]
    assert scores == sorted(scores, reverse=True)


@pytest.mark.parametrize("prompt", POSITIVE_GREET_PROMPTS)
def test_baseline_greet_triggers_on_positive_prompts(prompt, skills):
    match = best_match(prompt, skills)
    assert match is not None, f"baseline greet failed to fire on: {prompt!r}"
    assert match.skill.name == "greet"
    assert match.score >= 1
    assert match.matched_terms


@pytest.mark.parametrize("prompt", NEGATIVE_PROMPTS)
def test_baseline_greet_stays_quiet_on_unrelated_prompts(prompt, skills):
    match = best_match(prompt, skills)
    assert match is None, (
        f"baseline greet wrongly fired on unrelated prompt: {prompt!r}"
    )


def test_empty_skill_list_yields_no_match():
    assert best_match("hello world", []) is None


def test_matched_terms_are_lowercase_and_sorted(skills):
    match = best_match("Greet Hello", skills)
    assert match is not None
    terms = list(match.matched_terms)
    assert terms == sorted(terms)
    assert all(t == t.lower() for t in terms)
