"""Check every skill list, the frontmatter and repository release metadata."""

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"
# Documents that list every skill, with the link form each one uses. A document may
# split its list over several tables.
LISTS = {
    "README.md": r"\[`([\w-]+)`\]\(skills/\1/SKILL\.md\)",
    "skills/README.md": r"\[`([\w-]+)`\]\(\1/SKILL\.md\)",
    "wiki/README.md": r"\[`([\w-]+)`\]\(\.\./skills/\1/SKILL\.md\)",
    "wiki/index.md": r"\[\[skills/([\w-]+)\\\|\1\]\]",
}


def read(path):
    return path.read_text(encoding="utf-8-sig")


def read_list(root, file, errors):
    """Return {skill: version} from the table rows whose first cell is a skill link."""
    table = {}
    for line in read(root / file).splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)]
        if len(cells) < 3 or cells[0] or not cells[1].startswith(("[`", "[[")):
            continue
        link = re.fullmatch(LISTS[file], cells[1])
        if not link:
            errors.append(f"{file}: invalid skill row: {line}")
            continue
        if link[1] in table:
            errors.append(f"{file}: duplicate skill {link[1]}")
        table[link[1]] = cells[2]
    return table


def check(root):
    errors = []
    tables = {file: read_list(root, file, errors) for file in LISTS}

    folders = {
        p.name: p
        for p in (root / "skills").iterdir()
        if p.is_dir() and not p.name.startswith(".")
    }
    if not folders:
        errors.append("No skill directories found")
    for name in sorted(folders.keys() | set().union(*tables.values())):
        path = root / "skills" / name / "SKILL.md"
        if not path.is_file():
            errors.append(f"Missing {path}")
            continue
        parts = re.split(r"^---[ \t]*$", read(path), maxsplit=2, flags=re.M)
        if len(parts) != 3 or parts[0].strip():
            errors.append(f"{name}: invalid frontmatter")
            continue
        versions = re.findall(r"^version:[ \t]*(.*)$", parts[1], re.M)
        for file, table in tables.items():
            listed = table.get(name, "<missing>")
            if not re.fullmatch(VERSION, listed) or versions != [listed]:
                errors.append(f"{name}: {file}={listed}, SKILL.md={versions}")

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
