from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

from skill_loader import Skill
from trigger_matcher import keywords


ACTION_VERBS: frozenset[str] = frozenset({
    "send", "drop", "reply", "greet", "onboard", "welcome",
    "post", "say", "share", "ping", "compose", "introduce",
    "answer", "salute", "acknowledge",
})

TRIGGER_PHRASES: tuple[str, ...] = (
    "use when",
    "trigger when",
    "invoke when",
    "call when",
    "fire when",
)

SCOPE_QUALIFIERS: tuple[str, ...] = (
    "reserved for",
    "skip when",
    "skip if",
    "do not use",
    "only use when",
    "limited to",
    "exclusively for",
    "exception:",
)

BUZZWORDS: frozenset[str] = frozenset({
    "intelligent", "smart", "advanced", "solution",
    "leveraging", "leverage", "cutting", "edge",
    "capabilities", "deliver", "value", "innovative",
    "synergy", "seamless", "robust", "powerful",
})

META_SCOPE_TERMS: frozenset[str] = frozenset({
    "kind", "situations", "contexts", "things",
    "scenarios", "stuff", "items", "handles",
    "purpose", "general",
})

MIN_ACTION_VERBS: int = 2
MIN_CONTENT_KEYWORDS: int = 5


@dataclass(frozen=True)
class ChecklistResult:
    skill_name: str
    passed: bool
    issues: tuple[str, ...]


def evaluate_description(skill: Skill) -> ChecklistResult:
    text = skill.description.lower()
    issues: list[str] = []
    issues.extend(_check_action_verbs(text))
    issues.extend(_check_trigger_phrase(text))
    issues.extend(_check_scope_qualifier(text))
    issues.extend(_check_keyword_density(text))
    issues.extend(_check_buzzwords(text))
    issues.extend(_check_meta_scope_terms(text))
    return ChecklistResult(
        skill_name=skill.name,
        passed=not issues,
        issues=tuple(issues),
    )


def evaluate_all(skills: Iterable[Skill]) -> dict[str, ChecklistResult]:
    return {s.name: evaluate_description(s) for s in skills}


def format_checklist_report(results: dict[str, ChecklistResult]) -> str:
    header = f"{'skill':<20} {'status':<6} issues"
    rows = [header, "-" * 72]
    for name in sorted(results):
        rows.append(_format_row(results[name]))
    return "\n".join(rows)


def _format_row(result: ChecklistResult) -> str:
    status = "pass" if result.passed else "fail"
    issues = "; ".join(result.issues) if result.issues else "(none)"
    return f"{result.skill_name:<20} {status:<6} {issues}"


def _word_present(word: str, text: str) -> bool:
    return re.search(rf"\b{re.escape(word)}\b", text) is not None


def _find_words(words: Iterable[str], text: str) -> set[str]:
    return {w for w in words if _word_present(w, text)}


def _check_action_verbs(text: str) -> list[str]:
    found = _find_words(ACTION_VERBS, text)
    if len(found) >= MIN_ACTION_VERBS:
        return []
    return [
        f"needs at least {MIN_ACTION_VERBS} concrete action verbs "
        f"(found {sorted(found)!r})"
    ]


def _check_trigger_phrase(text: str) -> list[str]:
    if any(p in text for p in TRIGGER_PHRASES):
        return []
    return ["needs an explicit trigger phrase (e.g. 'use when ...')"]


def _check_scope_qualifier(text: str) -> list[str]:
    if any(q in text for q in SCOPE_QUALIFIERS):
        return []
    return [
        "needs an explicit scope qualifier "
        "(e.g. 'reserved for ...', 'skip if ...')"
    ]


def _check_keyword_density(text: str) -> list[str]:
    count = len(keywords(text))
    if count >= MIN_CONTENT_KEYWORDS:
        return []
    return [
        f"needs at least {MIN_CONTENT_KEYWORDS} content keywords "
        f"(found {count})"
    ]


def _check_buzzwords(text: str) -> list[str]:
    leaked = sorted(_find_words(BUZZWORDS, text))
    if not leaked:
        return []
    return [f"uses buzzword vocabulary: {leaked!r}"]


def _check_meta_scope_terms(text: str) -> list[str]:
    leaked = sorted(_find_words(META_SCOPE_TERMS, text))
    if not leaked:
        return []
    return [f"leans on meta-scope vocabulary: {leaked!r}"]
