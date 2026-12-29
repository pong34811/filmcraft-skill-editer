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
import filmcraft_control as control  # noqa: E402
import import_srt_filmcraft as importer  # noqa: E402

APP_TOKEN, WINDOWS_TOKEN = "a" * 64, "b" * 64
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


class LiveApp:
    """Stand-in for filmcraft-cli --bridge with one clip (sequences 1 vdo, 2 short) and a control token."""

    def __init__(self, tmp_path, monkeypatch):
        (tmp_path / "srt").mkdir()
        (tmp_path / "srt/c1.srt").write_text(SRT, encoding="utf-8")
        (tmp_path / "c.json").write_text('[{"id": "c1", "title_th": "t", "game": "g"}]')
        (tmp_path / "token").write_text(APP_TOKEN)
        monkeypatch.setenv("SUBFIX_DIR", str(tmp_path))
        monkeypatch.setenv("CANDIDATES_JSON", str(tmp_path / "c.json"))
        monkeypatch.setenv("FILMCRAFT_CONTROL_TOKEN", WINDOWS_TOKEN)
        monkeypatch.setattr(control, "TOKEN_FILE", tmp_path / "token")
        monkeypatch.setattr(sys, "argv", ["x"])
        monkeypatch.setattr(subprocess, "run", self.run)
        self.token, self.seq, self.imported, self.styles, self.keeps = APP_TOKEN, None, False, {}, {}

    def run(self, args, env=None, **_):
        def reply(out="", code=0, err=""):
            return SimpleNamespace(returncode=code, stdout=out and json.dumps(out), stderr=err)

        if (env or {"FILMCRAFT_CONTROL_TOKEN": WINDOWS_TOKEN})["FILMCRAFT_CONTROL_TOKEN"] != self.token:
            return reply(code=1, err="control authentication failed")
        args = [a for a in args[1:] if a not in ("--bridge", "--compact") and not a.startswith("127.")]
        if args == ["inspect", "project"]:
            kids = [{"name": f"t-g-{k}", "item": i, "type": "Sequence"} for i, k in ((1, "vdo"), (2, "short"))]
            return reply({"root": {"children": kids}})
        if args == ["inspect", "sequence"]:
            return reply({"id": self.seq, "name": "s", "video": []})
        if args[0] == "exec":
            style = {**self.styles.get(self.seq, {}), **self.keeps}
            track = {"id": 5, "name": "TH Subs", "captions": [{"text": "น้ำ"}], "style": style}
            return reply({"tracks": [track] if self.imported else []})
        for line in Path(args[1]).read_text(encoding="utf-8").splitlines():
            step = json.loads(line)
            if step["id"] == "sequence.open":
                self.seq, self.imported = step["params"]["item"], False
            elif step["id"] == "captions.import":
                self.imported = True
            elif step["id"] == "captions.setStyle":
                self.styles[self.seq] = step["params"]
        return reply({"ok": True})


@pytest.fixture
def app(tmp_path, monkeypatch):
    return LiveApp(tmp_path, monkeypatch)


def apply_subs():
    runpy.run_path(str(SUBS / "apply_subs_live.py"))


def two_pane():
    sys.argv[1:] = ["plan", "--seqs", "1"]
    runpy.run_path(str(ROOT / "skills/filmcraft-square/scripts/vertical_two_pane.py"))


def import_live():
    importer.Target(port=9876).run("captions.list")


def test_apply_subs_live_keeps_marks_and_position(app):
    apply_subs()
    assert_marks_fit_in_place(app.styles[1], "16x9")
    assert_marks_fit_in_place(app.styles[2], "1056x864")


@pytest.mark.parametrize(
    "key, stored", [("lineSpacing", 1.25), ("margin", 0.19), ("size", 40), ("font", "Inter")]
)
def test_apply_subs_live_fails_when_style_is_not_stored(app, capsys, key, stored):
    app.keeps = {key: stored}
    with pytest.raises(SystemExit) as error:
        apply_subs()
    assert key in str(error.value)
    assert '"ok": true' not in capsys.readouterr().out


@pytest.mark.parametrize("script", [apply_subs, import_live, two_pane])
def test_live_scripts_use_the_token_the_app_was_opened_with(app, script):
    script()


@pytest.mark.parametrize("script", [apply_subs, import_live, two_pane])
def test_refused_token_is_explained_without_showing_it(app, capsys, script):
    app.token = "c" * 64
    with pytest.raises(SystemExit) as error:
        script()
    shown = str(error.value) + "".join(capsys.readouterr())
    assert "control token" in shown and "filmcraft_control.py launch" in shown
    assert not any(t in shown for t in (APP_TOKEN, WINDOWS_TOKEN, app.token))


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


@pytest.mark.parametrize("value", ["1.25", "1.7", "NaN", "true", '"2.0"', "null"])
def test_day_plan_with_line_spacing_that_cuts_marks_is_refused(tmp_path, value):
    text = (KATY / "templates/day46-filmcraft-plan.json").read_text(encoding="utf-8")
    bad = tmp_path / "bad.json"
    bad.write_text(text.replace('"lineSpacing": 2.0', f'"lineSpacing": {value}'), encoding="utf-8")
    with pytest.raises(day.PlanError, match="lineSpacing"):
        day.load_plan(str(bad))
