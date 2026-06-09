from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


FRONTMATTER_DELIMITER = "---"


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    body: str
    path: Path


def load_skills(project_root: Path) -> list[Skill]:
    skills_dir = project_root / ".claude" / "skills"
    if not skills_dir.is_dir():
        return []
    manifests = sorted(skills_dir.glob("*/SKILL.md"))
    return [_parse_skill_file(p) for p in manifests]


def _parse_skill_file(path: Path) -> Skill:
    text = path.read_text(encoding="utf-8")
    frontmatter, body = _split_frontmatter(text)
    name = frontmatter.get("name")
    description = frontmatter.get("description")
    if not name or not description:
        raise ValueError(
            f"SKILL.md at {path} must declare both 'name' and 'description'"
        )
    return Skill(name=name, description=description, body=body.strip(), path=path)


def _split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != FRONTMATTER_DELIMITER:
        raise ValueError("SKILL.md must start with a '---' frontmatter delimiter")
    end_idx = _find_frontmatter_end(lines)
    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    return _parse_simple_yaml(fm_lines), body


def _find_frontmatter_end(lines: list[str]) -> int:
    for i in range(1, len(lines)):
        if lines[i].strip() == FRONTMATTER_DELIMITER:
            return i
    raise ValueError("Unterminated YAML frontmatter in SKILL.md")


def _parse_simple_yaml(lines: list[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            continue
        result[key.strip()] = _unquote(value.strip())
    return result


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value
