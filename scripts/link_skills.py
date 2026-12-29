"""Write the pointer files that let Claude Code, Codex, OpenCode and Antigravity CLI find every skill in this repo.

Claude Code looks in .claude/skills, Codex in .agents/skills, OpenCode in both and in
.opencode/skills, Antigravity CLI in .agents/skills and .agents/skills.json. The real skills stay
in skills/ and third_party/. Pointers are plain files because Git on Windows may not create symlinks.

    uv run --no-sync python scripts/link_skills.py           write them
    uv run --no-sync python scripts/link_skills.py --check   fail when one is missing or out of date
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT_DIRS = (".claude/skills", ".agents/skills")
# Claude Code and Codex get these as plugins, so a pointer in AGENT_DIRS would list them twice.
# Antigravity CLI reads .agents/skills.json (Codex does not).
OPENCODE_DIR = ".opencode/skills"
OPENCODE_ONLY = ("third_party/astral/", "third_party/caveman/")
ANTIGRAVITY_MANIFEST = ".agents/skills.json"
MARK = "<!-- Written by scripts/link_skills.py -->"


def manifest_text(root):
    """Return the Antigravity CLI .agents/skills.json content for third_party plugin skills."""
    entries = []
    for prefix in OPENCODE_ONLY:
        skills_dir = root / prefix / "skills"
        if skills_dir.is_dir():
            entries.append({"path": skills_dir.relative_to(root).as_posix()})
    return json.dumps({"entries": entries}, indent=2) + "\n"


def pointers(root):
    """Return {pointer path: text} for every skill in skills/ and third_party/."""
    found = {}
    sources = [*root.glob("skills/*/SKILL.md"), *root.glob("third_party/**/SKILL.md")]
    for source in sorted(sources):
        front = re.match(r"---\n.*?\n---\n", source.read_text(encoding="utf-8-sig"), re.S)
        if not front:
            raise ValueError(f"{source}: no frontmatter")
        name = source.parent.name
        folder = source.parent.relative_to(root).as_posix()
        text = (
            f"{front[0]}\n{MARK}\n\n"
            f"The skill itself is `{folder}/SKILL.md`, counted from the root of this repository. "
            f"Read that file now and follow it.\n"
            f"Paths in it are relative to `{folder}/`, not to the folder of this pointer.\n"
        )
        for agent in (OPENCODE_DIR,) if folder.startswith(OPENCODE_ONLY) else AGENT_DIRS:
            path = root / agent / name / "SKILL.md"
            if path in found:
                raise ValueError(f"two skills are named {name}")
            found[path] = text
    manifest = manifest_text(root)
    if '"path"' in manifest:
        found[root / ANTIGRAVITY_MANIFEST] = manifest
    return found


def stale(root, wanted):
    """Return pointers that are missing or differ, and old ones whose skill is gone."""
    changed = [
        p for p, text in wanted.items() if not p.is_file() or p.read_text(encoding="utf-8") != text
    ]
    # Other tools keep their own skills in these folders; only files with MARK are ours.
    gone = [
        p
        for agent in (*AGENT_DIRS, OPENCODE_DIR)
        for p in (root / agent).glob("*/SKILL.md")
        if p not in wanted and MARK in p.read_text(encoding="utf-8", errors="replace")
    ]
    return changed, gone


def main():
    wanted = pointers(ROOT)
    changed, gone = stale(ROOT, wanted)
    if "--check" in sys.argv[1:]:
        if changed or gone:
            sys.exit("Run scripts/link_skills.py:\n" + "\n".join(map(str, changed + gone)))
        print(f"{len(wanted)} skill pointers are up to date.")
        return
    for path in changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(wanted[path], encoding="utf-8", newline="\n")
    for path in gone:
        path.unlink()
    print(f"{len(changed)} written, {len(gone)} removed, {len(wanted)} in total.")


if __name__ == "__main__":
    main()
