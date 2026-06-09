from __future__ import annotations

from pathlib import Path

import pytest

from sample_prompts import (
    ANTI_PATTERN_SKILL_NAMES,
    CONCRETE_POSITIVE_PROMPTS,
    NEGATIVE_PROMPTS,
    POSITIVE_GREET_PROMPTS,
    POSITIVE_WELCOME_PROMPTS,
    PREVIOUSLY_AMBIGUOUS_PROMPT_RESOLUTIONS,
)
from skill_loader import load_skills
from trigger_matcher import best_match, keywords, score_prompt


REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def skills():
    return load_skills(REPO_ROOT)


@pytest.fixture(scope="module")
def skills_by_name(skills):
    return {s.name: s for s in skills}


def test_step5_anti_pattern_skills_are_registered(skills_by_name):
    missing = ANTI_PATTERN_SKILL_NAMES - skills_by_name.keys()
    assert missing == set(), (
        f"step 5 expects every anti-pattern skill to load; missing {sorted(missing)!r}"
    )


@pytest.mark.parametrize("name", sorted(ANTI_PATTERN_SKILL_NAMES))
def test_step5_anti_pattern_descriptions_have_no_action_verbs(name, skills_by_name):
    text = skills_by_name[name].description.lower()
    forbidden_verbs = ("send", "drop", "reply", "onboard", "welcome", "greet", "post")
    leaked = [v for v in forbidden_verbs if v in text]
    assert leaked == [], (
        f"anti-pattern {name!r} must NOT borrow concrete action verbs; leaked {leaked!r}"
    )


@pytest.mark.parametrize("name", sorted(ANTI_PATTERN_SKILL_NAMES))
def test_step5_anti_pattern_descriptions_have_no_explicit_trigger_phrase(
    name, skills_by_name
):
    text = skills_by_name[name].description.lower()
    assert "use when" not in text, (
        f"anti-pattern {name!r} would no longer be vague if it declared an "
        f"explicit 'use when ...' trigger phrase"
    )


@pytest.mark.parametrize("name", sorted(ANTI_PATTERN_SKILL_NAMES))
def test_step5_anti_pattern_descriptions_share_no_keywords_with_real_skills(
    name, skills_by_name
):
    anti = keywords(skills_by_name[name].description)
    greet_kw = keywords(skills_by_name["greet"].description)
    welcome_kw = keywords(skills_by_name["welcome"].description)
    overlap = anti & (greet_kw | welcome_kw)
    assert overlap == set(), (
        f"anti-pattern {name!r} must not share content keywords with the real "
        f"skills; overlap={sorted(overlap)!r}"
    )


@pytest.mark.parametrize("prompt", CONCRETE_POSITIVE_PROMPTS)
def test_step5_anti_patterns_score_zero_on_concrete_positive_prompts(prompt, skills):
    ranked = score_prompt(prompt, skills)
    anti_matches = [m for m in ranked if m.skill.name in ANTI_PATTERN_SKILL_NAMES]
    for m in anti_matches:
        assert m.score == 0, (
            f"anti-pattern {m.skill.name!r} stole signal on {prompt!r}: "
            f"score={m.score} matched_terms={m.matched_terms!r}"
        )


@pytest.mark.parametrize("prompt", CONCRETE_POSITIVE_PROMPTS)
def test_step5_anti_patterns_never_win_against_real_skills(prompt, skills):
    match = best_match(prompt, skills)
    assert match is not None, f"expected a real skill to win on {prompt!r}"
    assert match.skill.name not in ANTI_PATTERN_SKILL_NAMES, (
        f"anti-pattern {match.skill.name!r} wrongly beat the real skills on "
        f"{prompt!r}"
    )


@pytest.mark.parametrize("prompt", NEGATIVE_PROMPTS)
def test_step5_anti_patterns_do_not_fire_on_negative_prompts(prompt, skills):
    match = best_match(prompt, skills)
    assert match is None, (
        f"a skill (real or anti-pattern) wrongly fired on negative prompt "
        f"{prompt!r}: matched={match!r}"
    )


def test_step5_greet_still_wins_previously_ambiguous_prompts_with_anti_patterns_loaded(
    skills,
):
    for prompt, expected in PREVIOUSLY_AMBIGUOUS_PROMPT_RESOLUTIONS:
        match = best_match(prompt, skills)
        assert match is not None, f"step 5 must keep firing on {prompt!r}"
        assert match.skill.name == expected, (
            f"step 5 expects {expected!r} to keep winning {prompt!r} even with "
            f"anti-patterns in the registry; got {match.skill.name!r}"
        )


def test_step5_positive_greet_prompts_still_route_to_greet(skills):
    for prompt in POSITIVE_GREET_PROMPTS:
        match = best_match(prompt, skills)
        assert match is not None, f"greet must still fire on {prompt!r}"
        assert match.skill.name == "greet", (
            f"adding anti-patterns must not steal greet wins; {prompt!r} routed "
            f"to {match.skill.name!r}"
        )


def test_step5_positive_welcome_prompts_still_route_to_welcome(skills):
    for prompt in POSITIVE_WELCOME_PROMPTS:
        match = best_match(prompt, skills)
        assert match is not None, f"welcome must still fire on {prompt!r}"
        assert match.skill.name == "welcome", (
            f"adding anti-patterns must not steal welcome wins; {prompt!r} routed "
            f"to {match.skill.name!r}"
        )


def test_step5_registry_size_grew_by_exactly_three(skills):
    names = {s.name for s in skills}
    assert names == {"greet", "welcome"} | ANTI_PATTERN_SKILL_NAMES, (
        f"step 5 expects exactly the two real skills plus the three anti-patterns; "
        f"got {sorted(names)!r}"
    )
