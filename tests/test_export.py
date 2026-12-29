import json
import os
import sys
import threading
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/filmcraft-project-export/scripts"
sys.path.insert(0, str(SCRIPTS))
import batch_closeout_check as closeout  # noqa: E402
import export_state  # noqa: E402
import filmcraft_export_all as exporter  # noqa: E402

PRESET = "YouTube 1080p Full HD"


def sequence(name, *refs):
    return {
        "name": name,
        "kind": {
            "Sequence": {
                "settings": {"width": 1920, "height": 1080},
                "video_tracks": [{"items": [{"item": r, "start": 0, "duration": 0} for r in refs]}],
                "caption_tracks": [{"name": "TH Subs", "captions": [{"text": "ก", "start": 0, "duration": 0}]}],
            }
        },
    }


class Job:
    """A three-sequence project (20 nests 30) with a stand-in for the FilmCraft render."""

    def __init__(self, folder, monkeypatch):
        self.folder = folder
        self.project = folder / "job.fcproj"
        (folder / "a.mp4").write_bytes(b"aaaa")
        (folder / "b.mp4").write_bytes(b"bbbb")
        media = {
            str(i): {"name": n, "kind": {"Media": {"media": {"File": {"path": n}}, "proxy": None}}}
            for i, n in ((2, "a.mp4"), (3, "b.mp4"))
        }
        self.doc = {
            "schema_version": 19,
            "project": {
                "settings": {},
                "items": {
                    **media,
                    "10": sequence("one", 2),
                    "20": sequence("two", 30),
                    "30": sequence("nested", 3),
                },
                "saved_media_paths": {},
            },
            "view": {},
        }
        self.save()
        self.manifest = folder / "manifest.json"
        self.manifest.write_text(
            json.dumps([{"sequence": s, "preset": PRESET} for s in (10, 20)])
        )
        self.rendered = []
        self.tools = {"cli": "0.21.1", "presets": {PRESET: {"kbps": 16}}}
        self.monkeypatch = monkeypatch
        monkeypatch.setattr(exporter, "CLI", sys.executable)
        monkeypatch.setattr(exporter, "live_on", lambda project: False)
        monkeypatch.setattr(exporter, "cli_tools", lambda: self.tools)
        monkeypatch.setattr(exporter, "probe_duration", lambda path: 1.0)
        monkeypatch.setattr(exporter, "export_one", self.render)

    def save(self):
        self.project.write_text(json.dumps(self.doc), encoding="utf-8")

    def seq(self, sid):
        return self.doc["project"]["items"][str(sid)]["kind"]["Sequence"]

    def render(self, live, project, params):
        self.rendered.append(params["sequence"])
        out = Path(params["path"])
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(b"video")
        return True

    def run(self, *args):
        """Exit code plus the sequences rendered by this run."""
        self.rendered = []
        self.monkeypatch.setattr(
            sys,
            "argv",
            ["x", "--project", str(self.project), "--manifest", str(self.manifest), *args],
        )
        return exporter.main(), sorted(self.rendered)


@pytest.fixture
def job(tmp_path, monkeypatch):
    return Job(tmp_path, monkeypatch)


def test_second_run_skips_unchanged_sequences(job):
    assert job.run() == (0, [10, 20])
    assert job.run() == (0, [])


def test_force_exports_unchanged_sequences(job):
    job.run()
    assert job.run("--force") == (0, [10, 20])


def edit_caption(job):
    job.seq(10)["caption_tracks"][0]["captions"][0]["text"] = "ข"
    job.save()


def edit_nested_sequence(job):
    job.seq(30)["video_tracks"][0]["items"][0]["start"] = 5
    job.save()


def touch_nested_media(job):
    os.utime(job.folder / "b.mp4", (1, 1))


def change_output(job):
    (job.folder / "export/one_16x9.mp4").write_bytes(b"replaced")


def delete_output(job):
    (job.folder / "export/one_16x9.mp4").unlink()


def change_preset(job):
    job.tools["presets"][PRESET] = {"kbps": 20}


def update_cli(job):
    job.tools["cli"] = "0.22.0"


def change_settings(job):
    job.monkeypatch.setitem(exporter.EXPORT_SETTINGS, "hardwareEncoding", "off")


@pytest.mark.parametrize(
    "change, expected",
    [
        (edit_caption, [10]),
        (edit_nested_sequence, [20]),
        (touch_nested_media, [20]),
        (change_output, [10]),
        (delete_output, [10]),
        (change_preset, [10, 20]),
        (update_cli, [10, 20]),
        (change_settings, [10, 20]),
    ],
)
def test_change_exports_only_affected_sequences(job, change, expected):
    job.run()
    change(job)
    assert job.run() == (0, expected)
    assert job.run() == (0, [])


def lose_media(job):
    (job.folder / "a.mp4").unlink()


def use_unknown_item_kind(job):
    job.doc["project"]["items"]["2"]["kind"] = {"FutureKind": {}}
    job.save()


def use_unlisted_preset(job):
    job.tools["presets"].clear()


@pytest.mark.parametrize("doubt", [lose_media, use_unknown_item_kind, use_unlisted_preset])
def test_doubt_always_exports(job, doubt):
    job.run()
    doubt(job)
    assert 10 in job.run()[1]
    assert 10 in job.run()[1]


def test_unreadable_state_exports(job):
    job.run()
    export_state.state_path(job.project).write_text("{broken")
    assert job.run() == (0, [10, 20])


def test_project_saved_during_export_is_not_recorded(job):
    render = job.render

    def save_midway(live, project, params):
        if params["sequence"] == 10 and not job.rendered:
            edit_caption(job)
        return render(live, project, params)

    job.monkeypatch.setattr(exporter, "export_one", save_midway)
    job.run()
    job.monkeypatch.setattr(exporter, "export_one", render)
    assert job.run() == (0, [10])


def test_open_window_always_exports_one_at_a_time(job, capsys):
    job.run()
    job.monkeypatch.setattr(exporter, "live_on", lambda project: True)
    job.monkeypatch.setattr(exporter, "live_preflight", lambda project, entries: [])
    assert job.run("--jobs", "2") == (0, [10, 20])
    assert "--jobs 1" in capsys.readouterr().err


def test_dry_run_reports_skips_and_writes_nothing(job, capsys):
    assert job.run("--dry-run") == (0, [])
    assert not export_state.state_path(job.project).exists()
    job.run()
    edit_caption(job)
    capsys.readouterr()
    assert job.run("--dry-run") == (0, [])
    out = capsys.readouterr().out
    assert out.count("SKIP") == 1 and "two_16x9.mp4" in out.split("SKIP")[1]


def test_jobs_exports_at_the_same_time(job):
    together = threading.Barrier(2, timeout=10)
    render = job.render

    def wait_for_other(live, project, params):
        together.wait()
        return render(live, project, params)

    job.monkeypatch.setattr(exporter, "export_one", wait_for_other)
    assert job.run("--jobs", "2") == (0, [10, 20])
    assert job.run("--jobs", "2") == (0, [])


def test_failure_stops_later_exports_and_retries_next_run(job):
    def fail(live, project, params):
        job.rendered.append(params["sequence"])
        return False

    job.monkeypatch.setattr(exporter, "export_one", fail)
    assert job.run() == (1, [10])
    assert job.run() == (1, [10])


def test_jobs_must_be_positive(job):
    with pytest.raises(SystemExit) as error:
        job.run("--jobs", "0")
    assert error.value.code == 2


def test_closeout_accepts_older_mp4_only_after_verified_skip(job, capsys):
    def stale():
        capsys.readouterr()
        closeout.check_exports(
            "export", str(job.folder / "export"), 2, job.project.stat().st_mtime,
            project=str(job.project),
        )
        return capsys.readouterr().out.count("STALE")

    job.monkeypatch.setattr(closeout, "FFPROBE", None)
    job.run()
    edit_caption(job)
    later = job.project.stat().st_mtime + 60
    os.utime(job.project, (later, later))
    assert stale() == 2
    job.run()  # re-exports 10, verifies 20
    out = job.folder / "export/one_16x9.mp4"
    assert stale() == 0
    out.write_bytes(b"unverified copy")
    os.utime(out, (1, 1))
    assert stale() == 1
