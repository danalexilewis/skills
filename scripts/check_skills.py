#!/usr/bin/env python3
"""Check public skill layout, metadata and internal Markdown references offline."""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def check():
    problems = []
    entries = sorted(SKILLS.glob("*/SKILL.md"))
    if not entries:
        return ["No installable skills found in skills/<name>/SKILL.md"]
    for entry in entries:
        folder = entry.parent
        name = folder.name
        content = entry.read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---\n", content, flags=re.DOTALL)
        if not match:
            problems.append(f"{entry}: missing frontmatter")
            continue
        fields = {}
        for line in match.group(1).splitlines():
            pair = re.match(r"^([a-z_]+):\s*(.+)$", line)
            if not pair or pair.group(1) in fields:
                problems.append(f"{entry}: invalid or duplicate metadata line: {line}")
            else:
                fields[pair.group(1)] = pair.group(2).strip()
        if set(fields) != {"name", "description"}:
            problems.append(f"{entry}: only name and description frontmatter supported")
        if fields.get("name") != name or not re.fullmatch(r"[a-z][a-z0-9-]{0,39}", name):
            problems.append(f"{entry}: invalid folder or name")
        if len(fields.get("description", "")) < 60:
            problems.append(f"{entry}: description must explain when to use it")
        if not (folder / "agents" / "openai.yaml").is_file():
            problems.append(f"{entry}: missing agents/openai.yaml")
        for path in folder.rglob("*"):
            if not path.is_file():
                continue
            if path.is_symlink():
                problems.append(f"{path}: symlink not permitted in public skills")
            if path.suffix == ".md":
                text = path.read_text(encoding="utf-8")
                if "TODO" in text:
                    problems.append(f"{path}: unfinished TODO")
                for target in re.findall(r"\]\(([^)]+)\)", text):
                    target = target.split("#", 1)[0]
                    if not target or urlparse(target).scheme:
                        continue
                    dest = (path.parent / unquote(target)).resolve()
                    if not dest.is_relative_to(ROOT) or not dest.exists():
                        problems.append(f"{path}: broken internal reference {target}")
    return problems


if __name__ == "__main__":
    issues = check()
    if issues:
        for issue in issues:
            print("FAIL:", issue, file=sys.stderr)
        raise SystemExit(1)
    print(f"Skills OK: {len(list(SKILLS.glob('*/SKILL.md')))} discoverable skill(s)")
