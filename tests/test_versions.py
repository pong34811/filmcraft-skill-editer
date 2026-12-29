import subprocess
import sys
from pathlib import Path
from shutil import copyfile

import pytest

from scripts.check_versions import check


@pytest.fixture
def repo(tmp_path):
    skill = tmp_path / "skills/demo"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: demo\nversion: 0.1.0\n---\n")
    (tmp_path / "README.md").write_text("| [`demo`](skills/demo/SKILL.md) | 0.1.0 |\n")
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
