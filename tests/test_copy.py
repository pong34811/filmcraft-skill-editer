"""Unit tests for skills/youtube-downloader/scripts/stage_copy_verify.py."""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "youtube-downloader"
    / "scripts"
    / "stage_copy_verify.py"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("stage_copy_verify", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _good_probe(_path: Path) -> dict:
    return {"duration": 12.5, "video": True, "audio": True, "height": 1080}


def test_copy_uses_blake3_preserves_mtime_and_verifies(tmp_path, monkeypatch):
    mod = _load_module()
    if mod._blake3_hasher is None:
        pytest.skip("blake3 not installed in this test environment")

    st = tmp_path / "staging"
    dst = tmp_path / "dest"
    manifest = tmp_path / "manifest.json"
    st.mkdir()
    src = st / "vid1_demo.mp4"
    src.write_bytes(b"fake-mp4-data" * 1024)
    old_mtime = 1_700_000_000
    os.utime(src, (old_mtime, old_mtime))

    monkeypatch.setattr(mod, "probe", _good_probe)

    rc = mod.main([str(st), str(dst), "--ids", "vid1", "--manifest", str(manifest)])
    assert rc == 0

    out = dst / src.name
    assert out.is_file()
    assert not (dst / (src.name + ".part")).exists()
    assert out.read_bytes() == src.read_bytes()
    assert int(out.stat().st_mtime) == old_mtime

    data = json.loads(manifest.read_text(encoding="utf-8"))
    assert len(data) == 1
    row = data[0]
    assert row["action"] == "copied"
    assert row["verified"] is True
    assert row["hash_algo"] == "blake3"
    assert row["hash"] == row["blake3"]
    assert row["blake3"] == mod.file_hash(out, "blake3")


def test_fallback_to_sha256_without_blake3(tmp_path, monkeypatch, capsys):
    mod = _load_module()
    monkeypatch.setattr(mod, "_blake3_hasher", None)
    monkeypatch.setattr(mod, "probe", _good_probe)

    st = tmp_path / "staging"
    dst = tmp_path / "dest"
    manifest = tmp_path / "manifest.json"
    st.mkdir()
    src = st / "vid2_demo.mp4"
    src.write_bytes(b"fallback-content")

    rc = mod.main([str(st), str(dst), "--manifest", str(manifest)])
    assert rc == 0
    assert "falling back to sha256" in capsys.readouterr().err

    row = json.loads(manifest.read_text(encoding="utf-8"))[0]
    assert row["hash_algo"] == "sha256"
    assert row["hash"] == row["sha256"]
    assert row["sha256"] == mod.sha256(src)
    assert row["verified"] is True


def test_explicit_blake3_fails_when_missing(tmp_path, monkeypatch):
    mod = _load_module()
    monkeypatch.setattr(mod, "_blake3_hasher", None)

    st = tmp_path / "staging"
    dst = tmp_path / "dest"
    st.mkdir()
    (st / "vid.mp4").write_bytes(b"x")

    rc = mod.main([str(st), str(dst), "--hash", "blake3"])
    assert rc == 2


def test_kept_identical_and_mismatch_not_overwritten(tmp_path, monkeypatch):
    mod = _load_module()
    monkeypatch.setattr(mod, "probe", _good_probe)

    st = tmp_path / "staging"
    dst = tmp_path / "dest"
    manifest = tmp_path / "manifest.json"
    st.mkdir()
    dst.mkdir()

    same_src = st / "a_same.mp4"
    same_src.write_bytes(b"identical-bytes")
    (dst / same_src.name).write_bytes(b"identical-bytes")

    diff_src = st / "b_diff.mp4"
    diff_src.write_bytes(b"new-bytes-123")
    diff_dst = dst / diff_src.name
    diff_dst.write_bytes(b"old-bytes-999")

    rc = mod.main([str(st), str(dst), "--hash", "sha256", "--manifest", str(manifest)])
    assert rc == 1
    assert diff_dst.read_bytes() == b"old-bytes-999"

    rows = {r["file"]: r for r in json.loads(manifest.read_text(encoding="utf-8"))}
    assert rows["a_same.mp4"]["action"] == "kept-identical"
    assert rows["a_same.mp4"]["verified"] is True
    assert rows["b_diff.mp4"]["action"] == "MISMATCH-not-overwritten"
    assert rows["b_diff.mp4"]["verified"] is False


def test_failed_copy_removes_part_and_cleans_leftover_part(tmp_path, monkeypatch):
    mod = _load_module()
    monkeypatch.setattr(mod, "probe", lambda _p: {"duration": 0, "video": False, "audio": False})

    st = tmp_path / "staging"
    dst = tmp_path / "dest"
    manifest = tmp_path / "manifest.json"
    st.mkdir()
    dst.mkdir()

    src = st / "bad_clip.mp4"
    src.write_bytes(b"not-a-real-video")
    part = dst / (src.name + ".part")
    part.write_bytes(b"stale-partial")

    rc = mod.main([str(st), str(dst), "--hash", "sha256", "--manifest", str(manifest)])
    assert rc == 1
    assert not part.exists()
    assert not (dst / src.name).exists()

    row = json.loads(manifest.read_text(encoding="utf-8"))[0]
    assert row["action"] == "FAILED-copy-removed"


def test_readback_hash_mismatch_removes_part(tmp_path, monkeypatch):
    mod = _load_module()
    monkeypatch.setattr(mod, "probe", _good_probe)

    st = tmp_path / "staging"
    dst = tmp_path / "dest"
    st.mkdir()
    src = st / "corrupt.mp4"
    src.write_bytes(b"original-data")

    monkeypatch.setattr(mod, "file_hash", lambda _p, _algo="sha256": "0" * 64)

    rc = mod.main([str(st), str(dst), "--hash", "sha256"])
    assert rc == 1
    assert not (dst / src.name).exists()
    assert not (dst / (src.name + ".part")).exists()


def test_missing_id_fails(tmp_path, monkeypatch):
    mod = _load_module()
    monkeypatch.setattr(mod, "probe", _good_probe)

    st = tmp_path / "staging"
    dst = tmp_path / "dest"
    st.mkdir()
    (st / "vidA.mp4").write_bytes(b"video-a")

    rc = mod.main([str(st), str(dst), "--ids", "vidA,vidB", "--hash", "sha256"])
    assert rc == 1
