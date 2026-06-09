from __future__ import annotations

from pathlib import Path

import pytest

from sample_prompts import (
    NEGATIVE_PROMPTS,
    POSITIVE_GREET_PROMPTS,
    POSITIVE_WELCOME_PROMPTS,
    PREVIOUSLY_AMBIGUOUS_PROMPTS,
    PREVIOUSLY_AMBIGUOUS_PROMPT_RESOLUTIONS,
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
    assert {"greet", "welcome"}.issubset(names), (
        "step 3's overlapping pair must remain registered even after "
        f"step 5 adds anti-pattern skills; got {sorted(names)!r}"
    )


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


@pytest.mark.parametrize("prompt", PREVIOUSLY_AMBIGUOUS_PROMPTS)
def test_step4_previously_tied_prompts_now_have_a_strict_winner(prompt, skills):
    ranked = score_prompt(prompt, skills)
    top, runner_up = ranked[0], ranked[1]
    assert top.score > 0, f"expected nonzero top score on {prompt!r}"
    assert top.score > runner_up.score, (
        f"step 4 refactor should break the tie on {prompt!r}; got "
        f"{top.skill.name}={top.score} vs {runner_up.skill.name}={runner_up.score}"
    )


@pytest.mark.parametrize(
    "prompt,expected_winner", PREVIOUSLY_AMBIGUOUS_PROMPT_RESOLUTIONS
)
def test_step4_previously_tied_prompts_route_to_expected_skill(
    prompt, expected_winner, skills
):
    match = best_match(prompt, skills)
    assert match is not None, f"step 4 expects a match on {prompt!r}"
    assert match.skill.name == expected_winner, (
        f"step 4 expects {expected_winner!r} to win on {prompt!r}; "
        f"got {match.skill.name!r}"
    )


def test_step4_winner_is_stable_across_load_order(skills):
    prompt = "Open the conversation with a friendly hello."
    ranked_forward = score_prompt(prompt, skills)
    ranked_reverse = score_prompt(prompt, list(reversed(list(skills))))
    assert ranked_forward[0].skill.name == ranked_reverse[0].skill.name, (
        "step 4 refactor should make the winner depend on score, not load order"
    )
    assert ranked_forward[0].score == ranked_reverse[0].score


def test_empty_skill_list_yields_no_match():
    assert best_match("hello world", []) is None


def test_matched_terms_are_lowercase_and_sorted(skills):
    match = best_match("Greet Hello", skills)
    assert match is not None
    terms = list(match.matched_terms)
    assert terms == sorted(terms)
    assert all(t == t.lower() for t in terms)
