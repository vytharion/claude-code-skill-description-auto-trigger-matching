from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

from skill_loader import Skill


WORD_RE = re.compile(r"[a-z0-9]+")

STOPWORDS = frozenset({
    "a", "an", "and", "or", "the", "to", "of", "in", "on", "by",
    "for", "with", "use", "when", "user", "wants", "want", "someone",
    "is", "be", "this", "that", "it", "as", "at", "from", "you",
    "your", "can", "please", "would", "could", "should", "do",
})


@dataclass(frozen=True)
class TriggerMatch:
    skill: Skill
    score: int
    matched_terms: tuple[str, ...]


def tokenize(text: str) -> list[str]:
    return WORD_RE.findall(text.lower())


def keywords(text: str) -> set[str]:
    return {w for w in tokenize(text) if w not in STOPWORDS and len(w) > 1}


def score_prompt(prompt: str, skills: Iterable[Skill]) -> list[TriggerMatch]:
    prompt_tokens = set(tokenize(prompt))
    matches: list[TriggerMatch] = []
    for skill in skills:
        terms = keywords(skill.description)
        hits = sorted(terms & prompt_tokens)
        matches.append(
            TriggerMatch(skill=skill, score=len(hits), matched_terms=tuple(hits))
        )
    matches.sort(key=lambda m: m.score, reverse=True)
    return matches


def best_match(prompt: str, skills: Iterable[Skill]) -> TriggerMatch | None:
    ranked = score_prompt(prompt, skills)
    if not ranked:
        return None
    top = ranked[0]
    if top.score == 0:
        return None
    return top
