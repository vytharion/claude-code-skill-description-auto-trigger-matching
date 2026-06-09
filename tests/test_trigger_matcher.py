from __future__ import annotations

from pathlib import Path

import pytest

from sample_prompts import (
    AMBIGUOUS_PROMPTS,
    NEGATIVE_PROMPTS,
    POSITIVE_GREET_PROMPTS,
    POSITIVE_WELCOME_PROMPTS,
)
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


def test_step3_loads_both_overlapping_skills(skills):
    names = {s.name for s in skills}
    assert names == {"greet", "welcome"}


@pytest.mark.parametrize("prompt", POSITIVE_GREET_PROMPTS)
def test_baseline_greet_still_wins_on_positive_prompts(prompt, skills):
    match = best_match(prompt, skills)
    assert match is not None, f"baseline greet failed to fire on: {prompt!r}"
    assert match.skill.name == "greet", (
        f"expected greet to still win on {prompt!r}, got {match.skill.name}"
    )
    assert match.score >= 1
    assert match.matched_terms


@pytest.mark.parametrize("prompt", POSITIVE_WELCOME_PROMPTS)
def test_welcome_triggers_on_onboarding_intent_prompts(prompt, skills):
    match = best_match(prompt, skills)
    assert match is not None, f"welcome failed to fire on: {prompt!r}"
    assert match.skill.name == "welcome", (
        f"expected welcome to win on {prompt!r}, got {match.skill.name}"
    )
    assert match.score >= 1


@pytest.mark.parametrize("prompt", NEGATIVE_PROMPTS)
def test_neither_skill_fires_on_unrelated_prompts(prompt, skills):
    match = best_match(prompt, skills)
    assert match is None, (
        f"some skill wrongly fired on unrelated prompt: {prompt!r}"
    )


@pytest.mark.parametrize("prompt", AMBIGUOUS_PROMPTS)
def test_overlapping_skills_collide_with_tied_scores(prompt, skills):
    ranked = score_prompt(prompt, skills)
    top_two = ranked[:2]
    assert top_two[0].score > 0, (
        f"expected nonzero top score on ambiguous prompt: {prompt!r}"
    )
    assert top_two[0].score == top_two[1].score, (
        f"expected top two skills to tie on {prompt!r}; got "
        f"{top_two[0].skill.name}={top_two[0].score} vs "
        f"{top_two[1].skill.name}={top_two[1].score}"
    )
    names = {m.skill.name for m in top_two}
    assert names == {"greet", "welcome"}, (
        f"expected greet and welcome to tie on {prompt!r}; got {names}"
    )


def test_ambiguous_winner_is_decided_only_by_load_order(skills):
    prompt = "Open the conversation with a friendly hello."
    ranked_forward = score_prompt(prompt, skills)
    ranked_reverse = score_prompt(prompt, list(reversed(list(skills))))
    assert ranked_forward[0].score == ranked_reverse[0].score
    assert ranked_forward[0].skill.name != ranked_reverse[0].skill.name


def test_empty_skill_list_yields_no_match():
    assert best_match("hello world", []) is None


def test_matched_terms_are_lowercase_and_sorted(skills):
    match = best_match("Greet Hello", skills)
    assert match is not None
    terms = list(match.matched_terms)
    assert terms == sorted(terms)
    assert all(t == t.lower() for t in terms)
