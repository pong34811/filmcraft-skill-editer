"""Check the skill table, frontmatter and repository release metadata."""

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def check(root):
    errors = []
    table = {}
    for line in read(root / "README.md").splitlines():
        if not line.lstrip().startswith("|") or "](skills/" not in line:
            continue
        cells = line.split("|")
        link = re.fullmatch(r"\[`([\w-]+)`\]\(skills/\1/SKILL\.md\)", cells[1].strip())
        if not link or len(cells) < 3:
            errors.append(f"README.md: invalid skill row: {line}")
            continue
        name = link[1]
        if name in table:
            errors.append(f"README.md: duplicate skill {name}")
        table[name] = cells[2].strip()

    folders = {
        p.name: p
        for p in (root / "skills").iterdir()
        if p.is_dir() and not p.name.startswith(".")
    }
    if not folders:
        errors.append("No skill directories found")
    for name in sorted(table.keys() | folders.keys()):
        path = root / "skills" / name / "SKILL.md"
        if not path.is_file():
            errors.append(f"Missing {path}")
            continue
        parts = re.split(r"^---[ \t]*$", read(path), maxsplit=2, flags=re.M)
        if len(parts) != 3 or parts[0].strip():
            errors.append(f"{name}: invalid frontmatter")
            continue
        versions = re.findall(r"^version:[ \t]*(.*)$", parts[1], re.M)
        expected = table.get(name, "<missing>")
        if not re.fullmatch(VERSION, expected) or versions != [expected]:
            errors.append(f"{name}: README.md={expected}, SKILL.md={versions}")

    project = tomllib.loads(read(root / "pyproject.toml"))["project"]
    version = project["version"]
    lock = tomllib.loads(read(root / "uv.lock"))
    locked = [p["version"] for p in lock["package"] if p["name"] == project["name"]]
    if not re.fullmatch(VERSION, version) or locked != [version]:
        errors.append(f"pyproject.toml={version}, uv.lock={locked}")
    releases = [
        p.stem[1:]
        for p in (root / "Releases").glob("v*.md")
        if p.is_file() and re.fullmatch(VERSION, p.stem[1:])
    ]
    latest = max(releases, key=lambda v: tuple(map(int, v.split("."))), default=None)
    if latest != version:
        errors.append(f"pyproject.toml={version}, latest release={latest}")
    return errors


if __name__ == "__main__":
    try:
        problems = check(ROOT)
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(str(exc))
    if problems:
        sys.exit("\n".join(problems))
    print("Skill and project versions match.")
