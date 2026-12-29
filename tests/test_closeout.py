"""batch_closeout_check.py on a project that only has Main 16x9 and Short 9x16."""

import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/filmcraft-project-export/scripts"
sys.path.insert(0, str(SCRIPTS))
import batch_closeout_check as closeout  # noqa: E402

SRT = "1\n00:00:00,000 --> 00:00:01,000\nน้ำ\n"
SECOND = 254_016_000_000
MP4 = b"\0\0\0\x08ftyp" + b"\0\0\0\x10mdat12345678" + b"\0\0\0\x08moov"
GOOD = ("Katy404_Day56_16x9_final", "Katy404_Day56_9x16_final")


@pytest.fixture
def check(tmp_path, monkeypatch, capsys):
    def run(mp4s=GOOD, srts=None, project="katy404_day56", extra=(), video=None, data=MP4, srt=SRT, marks=()):
        items = {
            str(i): {"name": n, "kind": {"Sequence": {
                "settings": {"width": w, "height": h},
                "video_tracks": [{"items": [{"start": 10 * SECOND, "duration": 5 * SECOND}]}],
                "caption_tracks": [{"captions": [{"start": 0, "duration": SECOND}]}],
                **dict(marks),
            }}}
            for i, (n, w, h) in enumerate(
                [("Main 16x9", 1920, 1080), ("Short 9x16", 1080, 1920), *extra], 9
            )
        }
        path = tmp_path / f"{project}.fcproj"
        path.write_text(json.dumps({"project": {"items": items}}), encoding="utf-8")
        srt = srt.encode("utf-8")
        for folder, names, suffix, body in (
            ("export", mp4s, "mp4", data), ("subtitle", srts or mp4s, "srt", srt)
        ):
            (tmp_path / folder).mkdir()
            for name in names:
                (tmp_path / folder / f"{name}.{suffix}").write_bytes(body)

        def probe(path):
            shape = (1920, 1080) if "16x9" in Path(path).name else (1080, 1920)
            return {"seconds": 15.016, "width": shape[0], "height": shape[1], **(video or {})}

        monkeypatch.setattr(closeout, "FFPROBE", "ffprobe")
        monkeypatch.setattr(closeout, "probe_video", probe, raising=False)
        monkeypatch.setattr(closeout, "probe_duration", lambda path: 15.016, raising=False)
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


def test_swapped_aspects_are_reported(check):
    code, out = check(video={"width": 1080, "height": 1920})
    assert code == 1
    assert out.count("WRONG SHAPE") == 1


def test_mp4_with_missing_tail_is_reported(check):
    code, out = check(data=MP4[:-12])
    assert code == 1
    assert out.count("CUT OFF") == 2


@pytest.mark.parametrize("seconds", [5.0, 14.8, 20.0])
def test_mp4_of_the_wrong_length_is_reported(check, seconds):
    code, out = check(video={"seconds": seconds})
    assert code == 1
    assert out.count("WRONG LENGTH") == 2


def test_length_follows_in_and_out_marks(check):
    code, out = check(video={"seconds": 2.026}, marks={"mark_in": SECOND, "mark_out": 3 * SECOND}.items())
    assert code == 0, out


@pytest.mark.parametrize("srt", ["", "\n\n", "น้ำ"])
def test_empty_srt_is_reported(check, srt):
    code, out = check(srt=srt)
    assert code == 1
    assert out.count("EMPTY SRT") == 2


@pytest.mark.parametrize("project, stem", [("day1_11", "day11_1"), ("day11_1", "Day1_11"), ("day1_11", "day111")])
def test_digits_on_each_side_of_a_separator_are_not_joined(check, project, stem):
    code, out = check((f"{stem}_16x9_final", f"{stem}_9x16_final"), project=project)
    assert code == 1
    assert out.count("NAME MISMATCH ") == 4


def test_numbered_project_matches_its_own_files(check):
    code, out = check(("Day1-11_16x9_final", "Day1-11_9x16_final"), project="day1_11")
    assert code == 0, out
