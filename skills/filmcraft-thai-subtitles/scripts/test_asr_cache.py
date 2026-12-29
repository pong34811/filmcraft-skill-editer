"""ASR cache tests. No GPU, numpy or faster-whisper needed: only the model is faked."""
import importlib
import json
import os
import sys
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

CLIPS = [{"start": 0.5, "end": 1.0}, {"start": 2.0, "end": 3.0}]


class Job:
    """A work dir with one WAV, two local models, and a fake pipeline recording its use."""

    def __init__(self, root, asr, monkeypatch):
        self.root, self.asr, self.patch = root, asr, monkeypatch
        self.loads, self.transcribed = [], []
        self.device, self.compute, self.version = "cuda", "float16", "1.2.1"
        self.load_error = None
        (root / "wav").mkdir()
        self.wav("clip1", b"audio one")
        self.models = {}
        for name in ("a", "b"):
            path = root / "models" / name
            path.mkdir(parents=True)
            (path / "model.bin").write_bytes(name.encode())
            self.models[name] = str(path)

        monkeypatch.setattr(asr, "read_audio", lambda data: ([0.0] * asr.SR * 4))
        monkeypatch.setattr(asr, "boost", lambda x: x)
        monkeypatch.setattr(asr, "find_speech", lambda x: [dict(c) for c in CLIPS])
        monkeypatch.setattr(asr, "_load_pipeline", self._load)
        monkeypatch.setattr(asr, "_transcribe_one", self._transcribe)
        monkeypatch.setattr(asr.asr_cache, "versions", lambda: {"faster-whisper": self.version})
        monkeypatch.setattr(
            asr.gpu_env, "select_device",
            lambda device, compute: (
                self.device, self.compute if compute == "auto" else compute, "test"),
        )

    def _load(self, model, device, compute):
        if self.load_error and device == "cuda":
            raise RuntimeError(self.load_error)
        self.loads.append((Path(model).name, device, compute))
        return Path(model).name

    def _transcribe(self, pipe, audio, clips, batch):
        self.transcribed.append(pipe)
        return {i: f"{pipe} ข้อความ {i}" for i in range(len(clips))}

    def wav(self, name, data):
        (self.root / "wav" / f"{name}.wav").write_bytes(data)

    def run(self, *args):
        """Run main() and return the models loaded by this run only."""
        self.loads.clear()
        self.patch.setattr(sys, "argv", [
            "transcribe", "--dir", str(self.root),
            "--th-model", self.models["a"], "--b-model", self.models["b"], *args])
        self.asr.main()
        return [name for name, _, _ in self.loads]

    def tx(self, name="clip1"):
        return json.loads((self.root / "tx" / f"{name}.json").read_text(encoding="utf-8"))


@pytest.fixture
def job(tmp_path, monkeypatch):
    for name in ("numpy", "soundfile"):
        monkeypatch.setitem(sys.modules, name, types.ModuleType(name))
    monkeypatch.delitem(sys.modules, "transcribe_two_engine", raising=False)
    asr = importlib.import_module("transcribe_two_engine")
    yield Job(tmp_path, asr, monkeypatch)
    sys.modules.pop("transcribe_two_engine", None)


def test_hit_loads_no_model_and_restores_the_same_transcript(job):
    assert job.run("clip1") == ["a", "b"]
    first = job.tx()
    (job.root / "tx/clip1.json").unlink()
    job.patch.setattr(job.asr, "boost", lambda x: pytest.fail("audio was prepared on a cache hit"))
    assert job.run("clip1") == []
    assert job.tx() == first
    assert [c["a"] for c in first["chunks"]] == ["a ข้อความ 0", "a ข้อความ 1"]


def test_force_retranscribes_even_when_tx_exists(job):
    job.run()
    assert job.run() == []
    assert job.run("--force") == ["a", "b"]


def test_changed_audio_misses(job):
    job.run("clip1")
    job.wav("clip1", b"audio two")
    assert job.run("clip1") == ["a", "b"]


def test_same_audio_under_another_name_hits(job):
    job.run("clip1")
    job.wav("copy", b"audio one")
    assert job.run("copy") == []
    assert job.tx("copy")["id"] == "copy"


def test_changed_compute_type_misses(job):
    job.run("clip1")
    assert job.run("clip1", "--compute-type", "int8_float16") == ["a", "b"]
    assert job.run("clip1", "--compute-type", "float16") == []


def test_changed_faster_whisper_version_misses(job):
    job.run("clip1")
    job.version = "1.3.0"
    assert job.run("clip1") == ["a", "b"]


@pytest.mark.parametrize("table, option", [("VAD", "threshold"), ("DECODE", "beam_size")])
def test_changed_settings_miss(job, table, option):
    job.run("clip1")
    job.patch.setitem(getattr(job.asr, table), option, 0.9)
    assert job.run("clip1") == ["a", "b"]


def test_only_the_replaced_model_runs_again(job):
    job.run("clip1")
    path = Path(job.models["b"]) / "model.bin"
    path.write_bytes(b"reconverted")
    assert job.run("clip1") == ["b"]


def test_models_with_equal_size_and_time_differ(job):
    identity = job.asr.asr_cache.model_identity
    for path in job.models.values():
        os.utime(Path(path) / "model.bin", ns=(10**18, 10**18))
    assert identity(job.models["a"], None) != identity(job.models["b"], None)


def test_only_new_clips_are_transcribed(job):
    job.run("clip1")
    job.wav("clip2", b"audio two")
    job.transcribed.clear()
    job.run("clip1", "clip2")
    assert job.transcribed == ["a", "b"]


@pytest.mark.parametrize("damage", ["", "{", "[]", '{"clips": [], "text": ["x"]}'])
def test_damaged_entry_is_a_miss(job, damage):
    job.run("clip1")
    entries = list((job.root / "asr-cache").glob("*.json"))
    assert len(entries) == 2
    for entry in entries:
        entry.write_text(damage, encoding="utf-8")
    assert job.run("clip1") == ["a", "b"]
    assert job.run("clip1") == []


def test_cpu_fallback_is_not_stored_as_a_gpu_result(job):
    job.load_error = "CUDA failed with error out of memory"
    job.run("clip1")
    assert job.tx()["engine_a"]["device"] == "cpu"
    job.load_error = None
    assert job.run("clip1") == ["a", "b"]
    assert job.tx()["engine_a"]["device"] == "cuda"


def test_first_engine_survives_a_crash_in_the_second(job):
    good = job.models["b"]
    job.patch.setattr(job.asr, "_load_pipeline", lambda model, *rest: (
        job._load(model, *rest) if model != good else pytest.fail("crash")))
    with pytest.raises(pytest.fail.Exception):
        job.run("clip1")
    job.patch.setattr(job.asr, "_load_pipeline", job._load)
    assert job.run("clip1") == ["b"]


def test_versions_include_the_audio_filter_tool(job, monkeypatch):
    real = importlib.reload(job.asr.asr_cache)
    monkeypatch.setattr(real.metadata, "version", lambda name: "1")
    monkeypatch.setattr(real.subprocess, "check_output",
                        lambda *args, **kwargs: "ffmpeg version 9.1 Copyright\nbuilt with x")
    assert real.versions() == {
        "faster-whisper": "1", "ctranslate2": "1", "ffmpeg": "ffmpeg version 9.1 Copyright"}


def test_unwritable_cache_keeps_the_transcript(job, capsys):
    (job.root / "asr-cache").write_text("not a folder")
    job.run("clip1")
    assert len(job.tx()["chunks"]) == 2
    assert "cache not saved" in capsys.readouterr().err


def test_hub_model_is_identified_by_snapshot_revision(job, tmp_path):
    snapshot = tmp_path / "models--Systran--faster-whisper-medium/snapshots/08e178"
    snapshot.mkdir(parents=True)
    identity = job.asr.asr_cache.model_identity
    assert identity("medium", lambda name: str(snapshot)) == (
        "models--Systran--faster-whisper-medium@08e178")

    def missing(name):
        raise OSError("not downloaded")

    assert identity("medium", missing) is None


def test_moved_model_folder_keeps_its_identity(job, tmp_path):
    identity = job.asr.asr_cache.model_identity
    moved = tmp_path / "moved"
    before = identity(job.models["a"], None)
    os.replace(job.models["a"], moved)
    assert identity(str(moved), None) == before
