"""batch_closeout_check.py on a project that only has Main 16x9 and Short 9x16."""

import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/filmcraft-project-export/scripts"
sys.path.insert(0, str(SCRIPTS))
import batch_closeout_check as closeout  # noqa: E402

SRT = "1\n00:00:00,000 --> 00:00:01,000\nน้ำ\n"
GOOD = ("Katy404_Day56_16x9_final", "Katy404_Day56_9x16_final")


@pytest.fixture
def check(tmp_path, monkeypatch, capsys):
    def run(mp4s=GOOD, srts=None, project="katy404_day56", extra=()):
        items = {
            str(i): {"name": n, "kind": {"Sequence": {"settings": {"width": w, "height": h}}}}
            for i, (n, w, h) in enumerate(
                [("Main 16x9", 1920, 1080), ("Short 9x16", 1080, 1920), *extra], 9
            )
        }
        path = tmp_path / f"{project}.fcproj"
        path.write_text(json.dumps({"project": {"items": items}}), encoding="utf-8")
        for folder, names, suffix in (("export", mp4s, "mp4"), ("subtitle", srts or mp4s, "srt")):
            (tmp_path / folder).mkdir()
            for name in names:
                (tmp_path / folder / f"{name}.{suffix}").write_text(SRT, encoding="utf-8")
        monkeypatch.setattr(closeout, "FFPROBE", None)
        clips = 1 + len(extra) // 2
        where = ["--exports", str(tmp_path / "export")]
        monkeypatch.setattr(sys, "argv", ["x", "--project", str(path), "--clips", str(clips), *where])
        return closeout.main(), capsys.readouterr().out

    return run


@pytest.mark.parametrize(
    "project, mp4s",
    [
        ("katy404_day56", GOOD),
        ("katy404_day56_v2", GOOD),
        ("team_test", ("TeamTest_16x9_final", "TeamTest_9x16_final")),
    ],
)
def test_standard_pair_is_clean(check, project, mp4s):
    code, out = check(mp4s, project=project)
    assert (code, "OPEN ITEMS: none" in out) == (0, True), out


def test_pair_beside_named_timelines_is_clean(check):
    extra = [("Boss Fight", 1920, 1080), ("9x16 01 Boss Fight", 1080, 1920)]
    code, out = check((*GOOD, "Boss Fight_16x9", "Boss Fight_9x16"), extra=extra)
    assert code == 0, out


def test_missing_export_is_reported(check):
    code, out = check(GOOD[:1], srts=GOOD)
    assert code == 1
    assert "MISSING NAME katy404_day56_9x16_final.mp4" in out


def test_missing_srt_is_reported(check):
    code, out = check(GOOD, srts=GOOD[:1])
    assert code == 1
    assert "MISSING NAME SRT katy404_day56_9x16_final.srt" in out


@pytest.mark.parametrize(
    "wrong", ["Katy404_Day57_9x16_final", "Katy404_Day56_9x16_review", "Katy404_Day56_9x16"]
)
def test_wrong_name_is_reported(check, wrong):
    code, out = check((GOOD[0], wrong))
    assert code == 1
    assert f"NAME MISMATCH {wrong}.mp4" in out
    assert f"NAME MISMATCH SRT {wrong}.srt" in out


def test_wrong_name_in_a_folder_with_no_expected_timeline(tmp_path, capsys):
    assert closeout.check_names(str(tmp_path), {"16x9": []}, ["x_16x9.mp4"]) == 1
    assert "NAME MISMATCH x_16x9.mp4" in capsys.readouterr().out
