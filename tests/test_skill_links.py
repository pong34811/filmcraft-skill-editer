import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
links = runpy.run_path(str(ROOT / "scripts" / "link_skills.py"))


def test_repo_pointers_are_current():
    assert links["stale"](ROOT, links["pointers"](ROOT)) == ([], [])


def test_stale_finds_removed_skill_but_not_foreign_files(tmp_path):
    old = tmp_path / ".claude/skills/old/SKILL.md"
    foreign = tmp_path / ".claude/skills/foreign/SKILL.md"
    skill = tmp_path / "skills/new/SKILL.md"
    for path, text in ((old, links["MARK"]), (foreign, "mine"), (skill, "---\nname: new\n---\n")):
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")
    changed, gone = links["stale"](tmp_path, links["pointers"](tmp_path))
    assert {p.parent.name for p in changed} == {"new"} and len(changed) == 2
    assert gone == [old]


def test_plugin_skills_are_linked_for_opencode_and_antigravity_only(tmp_path):
    skill = tmp_path / "third_party/astral/skills/uv/SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("---\nname: uv\n---\n", encoding="utf-8")
    assert list(links["pointers"](tmp_path)) == [
        tmp_path / ".opencode/skills/uv/SKILL.md",
        tmp_path / ".agents/skills.json",
    ]
