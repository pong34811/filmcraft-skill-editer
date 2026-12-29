import subprocess
import sys
from pathlib import Path
from shutil import copyfile

import pytest

from scripts.check_versions import check


DOCS = {
    "README.md": "[`demo`](skills/demo/SKILL.md)",
    "skills/README.md": "[`demo`](demo/SKILL.md)",
    "wiki/README.md": "[`demo`](../skills/demo/SKILL.md)",
    "wiki/index.md": r"[[skills/demo\|demo]]",
}


@pytest.fixture
def repo(tmp_path):
    skill = tmp_path / "skills/demo"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: demo\nversion: 0.1.0\n---\n")
    (tmp_path / "wiki").mkdir()
    for file, link in DOCS.items():
        (tmp_path / file).write_text(f"| {link} | 0.1.0 |\n")
    meta = 'name = "example"\nversion = "0.10.0"\n'
    (tmp_path / "pyproject.toml").write_text("[project]\n" + meta)
    (tmp_path / "uv.lock").write_text("[[package]]\n" + meta)
    (tmp_path / "Releases").mkdir()
    for v in ("0.9.0", "0.10.0"):
        (tmp_path / f"Releases/v{v}.md").touch()
    return tmp_path


def test_numeric_release_order(repo):
    assert check(repo) == []


def test_mismatch_exits_one(repo):
    script = Path(__file__).parents[1] / "scripts/check_versions.py"
    (repo / "scripts").mkdir()
    target = copyfile(script, repo / "scripts/check_versions.py")
    path = repo / "README.md"
    path.write_text(path.read_text().replace("0.1.0", "0.1.1"))
    result = subprocess.run([sys.executable, target], capture_output=True, text=True)
    assert result.returncode == 1
    assert (
        "demo" in result.stderr
        and "0.1.1" in result.stderr
        and "0.1.0" in result.stderr
    )


@pytest.mark.parametrize(
    "file", ["README.md", "skills/demo/SKILL.md", "Releases/v0.10.0.md"]
)
def test_missing_entry(repo, file):
    path = repo / file
    if file == "README.md":
        path.write_text("")
    else:
        path.unlink()
    assert check(repo)


def test_duplicate(repo):
    path = repo / "README.md"
    path.write_text(path.read_text() * 2)
    assert "duplicate" in check(repo)[0]


def test_stale_lock(repo):
    path = repo / "uv.lock"
    path.write_text(path.read_text().replace("0.10.0", "0.9.0"))
    assert "uv.lock" in check(repo)[0]


@pytest.mark.parametrize("file", DOCS)
@pytest.mark.parametrize("old, new", [("0.1.0", "0.1.1"), ("demo", "other"), ("0.1.0", "")])
def test_every_skill_list_is_checked(repo, file, old, new):
    path = repo / file
    path.write_text(path.read_text().replace(old, new))
    assert any(file in error for error in check(repo))


def test_second_table_is_checked(repo):
    skill = repo / "skills/vendor"
    skill.mkdir()
    (skill / "SKILL.md").write_text("---\nname: vendor\nversion: 4.0.0\n---\n")
    for file, link in DOCS.items():
        path = repo / file
        row = link.replace("demo", "vendor")
        path.write_text(path.read_text() + f"\n## Third-party\n\n| {row} | 4.0.0 |\n")
    assert check(repo) == []
    path = repo / "README.md"
    path.write_text(path.read_text().replace("4.0.0", "4.0.1"))
    assert check(repo) == ["vendor: README.md=4.0.1, SKILL.md=['4.0.0']"]


def test_unrelated_tables_are_ignored(repo):
    path = repo / "README.md"
    path.write_text(path.read_text() + "| Agent | Role |\n|---|---|\n| claude | lead |\n"
                    "| [v0.10.0](Releases/v0.10.0.md) | notes |\n")
    assert check(repo) == []
