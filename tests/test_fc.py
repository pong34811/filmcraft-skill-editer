import json
import os
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

import pytest

import filmcraft_cli as cli


def invoke(tmp_path, *args, expected=0, **env):
    # Avoid the Windows system fc.exe and the shell builtin.
    binary = Path(sysconfig.get_path("scripts")) / (
        "fc.exe" if os.name == "nt" else "fc"
    )
    result = subprocess.run(
        [binary, *args],
        cwd=tmp_path,
        env={**os.environ, **env},
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    data = json.loads(result.stdout)
    assert result.returncode == data["exit_code"] == expected, result
    return data, result.stderr


def test_installed_help(tmp_path):
    data, logs = invoke(tmp_path, "--help")
    assert set(data["stages"]) == {"asr", "align", "export", "qc", "copy"}
    assert not logs


@pytest.mark.parametrize("stage", ["qc", "copy", "export"])
def test_child_help(tmp_path, stage):
    data, logs = invoke(tmp_path, stage, "--help")
    assert data["child_exit_code"] == 0
    assert "usage:" in logs.lower()


def test_usage(tmp_path):
    data, logs = invoke(tmp_path, "qc", expected=2)
    assert data["child_exit_code"] == 2 and "usage:" in logs.lower()
    for args in [[], ["unknown"], ["align", "--bad"], ["--job", "missing", "qc"]]:
        data, _ = invoke(tmp_path, *args, expected=2)
        assert data["child_exit_code"] is None


def test_environment(tmp_path):
    data, _ = invoke(tmp_path, "copy", "source", "dest", expected=2, PATH="")
    assert data["child_exit_code"] is None and "ffprobe" in data["error"]


def test_failed_copy_with_timing(tmp_path):
    # Empty staging fails before probing. Supply an executable for the PATH check.
    probe = tmp_path / ("ffprobe.exe" if os.name == "nt" else "ffprobe")
    shutil.copy2(sys.executable, probe)
    job = tmp_path / "งาน 1"
    job.mkdir()
    data, logs = invoke(
        tmp_path, "--job", job, "copy", job, "dest", expected=1, PATH=str(tmp_path)
    )
    assert data["child_exit_code"] == 1 and "FAIL" in logs
    row = json.loads((job / "_qc/timing.jsonl").read_text())
    assert row["stage"] == "copy" and row["exit_code"] == 1


@pytest.mark.parametrize("stage", cli.STAGES)
def test_forwarding(monkeypatch, stage):
    monkeypatch.setattr(cli, "requirements", lambda name: None)

    def child(cmd, stdout, check):
        assert stdout is sys.stderr
        assert cmd == [sys.executable, str(cli.STAGES[stage]), "งาน 1"]
        return subprocess.CompletedProcess(cmd, 17)

    monkeypatch.setattr(subprocess, "run", child)
    assert cli.dispatch([stage, "งาน 1"]) == (1, 17, {"stage": stage})
