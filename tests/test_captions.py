"""Every script that styles TH Subs must leave room for stacked Thai marks without moving the text."""

import json
import re
import runpy
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUBS = ROOT / "skills/filmcraft-thai-subtitles/scripts"
KATY = ROOT / "skills/katy404-series-workflow"
sys.path[:0] = [str(SUBS), str(KATY / "scripts")]
import build_fc_day as day  # noqa: E402
import import_srt_filmcraft as importer  # noqa: E402

SRT = "1\n00:00:00,000 --> 00:00:01,000\nน้ำ\n"
# margin that put the text in the approved place at FilmCraft's default lineSpacing 1.25
APPROVED = {"16x9": 0.19, "1056x864": 0.45, "608x1312": 0.2974}


def assert_marks_fit_in_place(style, layout):
    assert style["lineSpacing"] >= 1.9  # 1.7 clips "น้ำ" in 608x1312 and 1.8 has no pixel to spare
    grown = (style["lineSpacing"] - 1.25) * style["size"] / 1080 / 2
    assert style["margin"] + grown == pytest.approx(APPROVED[layout], abs=1 / 1920)  # within 1 px


def run_import(tmp_path, monkeypatch, *args, stored=None):
    srt = tmp_path / "a.srt"
    srt.write_text(SRT, encoding="utf-8")
    project = tmp_path / "a.fcproj"
    project.write_text("{}")
    sent = {}

    def run(self, cmd, params=None, save=False):
        if cmd == "captions.import":
            sent["track"] = 1
            return {"track": 1, "sequence": 9}
        if cmd == "captions.setStyle":
            sent.update(params)
        if cmd == "captions.list":
            style = {**sent, **(stored or {})}
            return {"tracks": [{"id": 1, "label": "C1", "captions": [{}], "style": style}] if sent else []}

    monkeypatch.setattr(importer.Target, "run", run)
    monkeypatch.setattr(sys, "argv", ["x", "--project", str(project), "--srt", str(srt), *args])
    importer.main()
    return sent


@pytest.mark.parametrize(
    "layout, args",
    [
        ("16x9", []),
        ("1056x864", ["--format", "9x16"]),
        ("608x1312", ["--format", "9x16", "--layout", "608x1312"]),
    ],
)
def test_import_keeps_marks_and_position(tmp_path, monkeypatch, layout, args):
    assert_marks_fit_in_place(run_import(tmp_path, monkeypatch, *args), layout)


def test_import_fails_when_line_spacing_is_not_stored(tmp_path, monkeypatch):
    with pytest.raises(SystemExit) as error:
        run_import(tmp_path, monkeypatch, stored={"lineSpacing": 1.25})
    assert error.value.code == 1


def test_apply_subs_live_keeps_marks_and_position(tmp_path, monkeypatch):
    (tmp_path / "srt").mkdir()
    (tmp_path / "srt/c1.srt").write_text(SRT, encoding="utf-8")
    (tmp_path / "c.json").write_text('[{"id": "c1", "title_th": "t", "game": "g"}]')
    monkeypatch.setenv("SUBFIX_DIR", str(tmp_path))
    monkeypatch.setenv("CANDIDATES_JSON", str(tmp_path / "c.json"))
    monkeypatch.setattr(sys, "argv", ["x"])
    state, styles = {}, {}

    def run(args, **_):
        out = {}
        if args[1:3] == ["inspect", "project"]:
            kids = [{"name": f"t-g-{k}", "item": i, "type": "Sequence"} for i, k in ((1, "vdo"), (2, "short"))]
            out = {"root": {"children": kids}}
        elif args[1:3] == ["inspect", "sequence"]:
            out = {"id": state["seq"]}
        elif args[1] == "exec":
            tracks = [{"id": 5, "name": "TH Subs", "captions": [{"text": "น้ำ"}]}]
            out = {"tracks": tracks if state["imported"] else []}
        else:
            for line in Path(args[2]).read_text(encoding="utf-8").splitlines():
                step = json.loads(line)
                if step["id"] == "sequence.open":
                    state.update(seq=step["params"]["item"], imported=False)
                elif step["id"] == "captions.import":
                    state["imported"] = True
                elif step["id"] == "captions.setStyle":
                    styles[state["seq"]] = step["params"]
        return SimpleNamespace(returncode=0, stdout=json.dumps(out), stderr="")

    monkeypatch.setattr(subprocess, "run", run)
    runpy.run_path(str(SUBS / "apply_subs_live.py"))
    assert_marks_fit_in_place(styles[1], "16x9")
    assert_marks_fit_in_place(styles[2], "1056x864")


def test_day_plan_keeps_marks_and_position(monkeypatch):
    plan = day.load_plan(str(KATY / "templates/day46-filmcraft-plan.json"))
    sent = []

    def exec_cmd(proj, cmd, params=None, save=True):
        if cmd == "captions.setStyle":
            sent.append(params)
        return {"tracks": [], "track": 1}

    monkeypatch.setattr(day, "exec_cmd", exec_cmd)
    for layout, key in (("16x9", "margin_16x9"), ("1056x864", "margin_9x16")):
        day.captions("p", plan, 1, plan["captions"][key])
        assert_marks_fit_in_place(sent[-1], layout)


def test_day_plan_without_line_spacing_is_refused(tmp_path):
    text = (KATY / "templates/day46-filmcraft-plan.json").read_text(encoding="utf-8")
    old = tmp_path / "old.json"
    old.write_text(re.sub(r'"lineSpacing": [\d.]+,\s*', "", text), encoding="utf-8")
    with pytest.raises(day.PlanError, match="lineSpacing"):
        day.load_plan(str(old))
