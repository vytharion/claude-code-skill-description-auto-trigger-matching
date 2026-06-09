from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from sample_prompts import (
    NEGATIVE_PROMPTS,
    POSITIVE_GREET_PROMPTS,
    POSITIVE_WELCOME_PROMPTS,
)
from skill_loader import Skill
from trigger_matcher import best_match


@dataclass(frozen=True)
class PromptCase:
    prompt: str
    expected_skill: str | None


@dataclass(frozen=True)
class SkillMetrics:
    skill_name: str
    true_positives: int
    false_positives: int
    false_negatives: int
    precision: float | None
    recall: float | None


def build_default_matrix() -> tuple[PromptCase, ...]:
    cases: list[PromptCase] = []
    cases.extend(PromptCase(p, "greet") for p in POSITIVE_GREET_PROMPTS)
    cases.extend(PromptCase(p, "welcome") for p in POSITIVE_WELCOME_PROMPTS)
    cases.extend(PromptCase(p, None) for p in NEGATIVE_PROMPTS)
    return tuple(cases)


def _winner_name(prompt: str, skills: Sequence[Skill]) -> str | None:
    match = best_match(prompt, skills)
    return match.skill.name if match is not None else None


def _safe_ratio(numerator: int, denominator: int) -> float | None:
    if denominator == 0:
        return None
    return numerator / denominator


def _classify(
    expected: str | None, winner: str | None, target: str
) -> tuple[int, int, int]:
    if expected == target and winner == target:
        return 1, 0, 0
    if expected != target and winner == target:
        return 0, 1, 0
    if expected == target and winner != target:
        return 0, 0, 1
    return 0, 0, 0


def evaluate_skill(
    skill_name: str,
    cases: Iterable[PromptCase],
    skills: Sequence[Skill],
) -> SkillMetrics:
    tp = fp = fn = 0
    for case in cases:
        winner = _winner_name(case.prompt, skills)
        dtp, dfp, dfn = _classify(case.expected_skill, winner, skill_name)
        tp += dtp
        fp += dfp
        fn += dfn
    return SkillMetrics(
        skill_name=skill_name,
        true_positives=tp,
        false_positives=fp,
        false_negatives=fn,
        precision=_safe_ratio(tp, tp + fp),
        recall=_safe_ratio(tp, tp + fn),
    )


def evaluate_all(
    cases: Iterable[PromptCase],
    skills: Sequence[Skill],
) -> dict[str, SkillMetrics]:
    case_list = list(cases)
    return {s.name: evaluate_skill(s.name, case_list, skills) for s in skills}


def format_report(metrics_by_name: dict[str, SkillMetrics]) -> str:
    header = f"{'skill':<20} {'precision':>10} {'recall':>10} {'tp':>4} {'fp':>4} {'fn':>4}"
    rows = [header, "-" * len(header)]
    for name in sorted(metrics_by_name):
        rows.append(_format_row(metrics_by_name[name]))
    return "\n".join(rows)


def _format_row(m: SkillMetrics) -> str:
    p = _format_ratio(m.precision)
    r = _format_ratio(m.recall)
    return f"{m.skill_name:<20} {p:>10} {r:>10} {m.true_positives:>4} {m.false_positives:>4} {m.false_negatives:>4}"


def _format_ratio(value: float | None) -> str:
    if value is None:
        return "n/a"
    return f"{value:.2f}"
