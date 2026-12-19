"""Copy finished MP4s from a local staging folder to a destination (e.g. Google Drive) and verify them.

Hashes every staging file BEFORE copying (staging folders have been deleted by other
processes mid-job), copies only missing files, never overwrites a different file, then
checks size + SHA-256 + ffprobe streams/duration on the destination.

Usage:
  py -3.13 stage_copy_verify.py <staging_dir> <dest_dir> [--ids ID1,ID2,...] [--manifest out.json]
Exit code 0 only when every file (and every --ids entry) is verified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(p: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,height",
         "-of", "json", str(p)],
        capture_output=True, text=True, encoding="utf-8",
    )
    if r.returncode != 0:
        return {"error": r.stderr.strip()}
    d = json.loads(r.stdout)
    types = [s.get("codec_type") for s in d.get("streams", [])]
    heights = [s.get("height") for s in d.get("streams", []) if s.get("codec_type") == "video"]
    return {"duration": float(d.get("format", {}).get("duration", 0) or 0),
            "video": "video" in types, "audio": "audio" in types,
            "height": heights[0] if heights else None}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("staging")
    ap.add_argument("dest")
    ap.add_argument("--ids", default="", help="comma-separated video IDs that must each have one MP4")
    ap.add_argument("--manifest", default="", help="write JSON results here")
    a = ap.parse_args()

    st, dst = Path(a.staging), Path(a.dest)
    files = sorted(p for p in st.glob("*.mp4") if p.stat().st_size > 0)
    if not files:
        print(f"FAIL: no non-empty MP4 in {st}")
        return 1

    # 1. reference hashes first
    ref: dict[str, dict] = {}
    for p in files:
        digest = sha256(p)
        ref[p.name] = {"size": p.stat().st_size, "sha256": digest}
        print(f"hashed  {p.name}  {digest[:16]}")

    dst.mkdir(parents=True, exist_ok=True)
    results, ok = [], True
    for p in files:
        out = dst / p.name
        part = out.with_name(out.name + ".part")
        r = {"file": p.name, **ref[p.name]}
        try:
            if part.exists():
                part.unlink()  # leftover of an interrupted earlier run
            if out.exists():
                if out.stat().st_size == r["size"] and sha256(out) == r["sha256"]:
                    r["action"] = "kept-identical"
                else:
                    r["action"] = "MISMATCH-not-overwritten"
                    r["verified"] = False
                    ok = False
                    results.append(r)
                    print(f"FAIL    {p.name}: destination differs; left untouched", flush=True)
                    continue
            else:
                # copy + verify under a .part name; only a complete, verified copy gets the real name
                shutil.copy2(p, part)
                r["action"] = "copied"
            target = out if out.exists() else part
            dsize, dsha = target.stat().st_size, sha256(target)
            r["verified"] = dsize == r["size"] and dsha == r["sha256"]
            r["probe"] = probe(target)
            pr = r["probe"]
            good = bool(r["verified"] and pr.get("video") and pr.get("audio") and pr.get("duration", 0) > 0)
            if target == part:
                if good:
                    os.replace(part, out)
                else:
                    r["action"] = "FAILED-copy-removed"
                    part.unlink(missing_ok=True)
            ok &= good
            print(f"{'OK' if good else 'FAIL':7} {p.name}  {r['action']}  "
                  f"{pr.get('height')}p  {pr.get('duration', 0):.1f}s", flush=True)
        except Exception as e:  # one bad file must not stop the others or skip the manifest
            ok = False
            r["action"] = "ERROR"
            r["verified"] = False
            r["error"] = f"{type(e).__name__}: {e}"
            try:
                part.unlink(missing_ok=True)
            except OSError:
                pass
            print(f"FAIL    {p.name}: {r['error']}", flush=True)
        results.append(r)

    for vid in filter(None, a.ids.split(",")):
        n = sum(1 for r in results if r["file"].startswith(vid) and r.get("verified"))
        if n != 1:
            ok = False
            print(f"FAIL    id {vid}: {n} verified MP4 (need 1)")

    if a.manifest:
        Path(a.manifest).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ALL OK" if ok else "NOT OK")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
