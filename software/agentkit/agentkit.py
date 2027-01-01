#!/usr/bin/env python3
"""agentkit — local skill runner for coding agents."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILLS_DIR = ROOT / "skills"

HEADER_RE = re.compile(
    r"^---\s*\n(.*?)\n---\s*\n(.*)$",
    re.DOTALL,
)


def parse_skill(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    match = HEADER_RE.match(text)
    meta: dict[str, str] = {"name": path.stem, "description": ""}
    body = text
    if match:
        header, body = match.group(1), match.group(2)
        for line in header.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                meta[key.strip().lower()] = value.strip()
    meta["body"] = body.strip()
    meta["path"] = str(path)
    return meta


def load_skills() -> list[dict]:
    if not SKILLS_DIR.exists():
        return []
    skills = []
    for path in sorted(SKILLS_DIR.glob("*.md")):
        skills.append(parse_skill(path))
    return skills


def find_skill(name: str) -> dict | None:
    name = name.lower().strip()
    for skill in load_skills():
        if skill["name"].lower() == name:
            return skill
    return None


def cmd_list(_: argparse.Namespace) -> int:
    skills = load_skills()
    if not skills:
        print("No skills found in ./skills")
        return 1
    width = max(len(s["name"]) for s in skills)
    for skill in skills:
        desc = skill.get("description") or ""
        print(f"{skill['name']:<{width}}  {desc}")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    skill = find_skill(args.name)
    if not skill:
        print(f"Skill not found: {args.name}", file=sys.stderr)
        return 1
    print(f"# {skill['name']}")
    if skill.get("description"):
        print(skill["description"])
        print()
    print(skill["body"])
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    skill = find_skill(args.name)
    if not skill:
        print(f"Skill not found: {args.name}", file=sys.stderr)
        return 1
    task = args.task.strip()
    prompt = (
        f"You are following the skill `{skill['name']}`.\n\n"
        f"## Skill\n{skill['body']}\n\n"
        f"## Task\n{task}\n"
    )
    print(prompt)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local AI skill runner")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="list available skills")
    p_list.set_defaults(func=cmd_list)

    p_show = sub.add_parser("show", help="show a skill")
    p_show.add_argument("name")
    p_show.set_defaults(func=cmd_show)

    p_prompt = sub.add_parser("prompt", help="build a prompt from a skill + task")
    p_prompt.add_argument("name")
    p_prompt.add_argument("task")
    p_prompt.set_defaults(func=cmd_prompt)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
