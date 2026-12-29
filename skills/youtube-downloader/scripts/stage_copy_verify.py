"""Copy finished MP4s from a local staging folder to a destination (e.g. Google Drive) and verify them.

Copies missing files to a `.part` file while computing a BLAKE3 hash on the fly
(falling back to SHA-256 when `blake3` is not installed), preserves modification time,
never overwrites a different file, then reads back the destination file to verify
size + hash + ffprobe streams/duration before renaming `.part` into place.

Usage:
  py -3.13 stage_copy_verify.py <staging_dir> <dest_dir> [--ids ID1,ID2,...] [--manifest out.json] [--hash auto|blake3|sha256]
Exit code 0 only when every file (and every --ids entry) is verified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

try:
    from blake3 import blake3 as _blake3_hasher
except ImportError:
    _blake3_hasher = None

CHUNK_SIZE = 8 * 1024 * 1024


def select_algo(requested: str = "auto") -> str:
    if requested == "auto":
        return "blake3" if _blake3_hasher is not None else "sha256"
    if requested == "blake3" and _blake3_hasher is None:
        raise RuntimeError("blake3 is not installed; install blake3 or use --hash sha256/auto")
    if requested not in ("blake3", "sha256"):
        raise ValueError(f"unsupported hash algorithm: {requested}")
    return requested


def _new_hasher(algo: str):
    if algo == "blake3":
        if _blake3_hasher is None:
            raise RuntimeError("blake3 is not installed")
        return _blake3_hasher()
    if algo == "sha256":
        return hashlib.sha256()
    raise ValueError(f"unsupported hash algorithm: {algo}")


def file_hash(p: Path, algo: str = "sha256") -> str:
    h = _new_hasher(algo)
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256(p: Path) -> str:
    return file_hash(p, "sha256")


def copy_and_hash(src: Path, dst: Path, algo: str) -> tuple[int, str]:
    """Copy src to dst while hashing src chunks in one pass, preserving timestamps."""
    h = _new_hasher(algo)
    written = 0
    with src.open("rb") as fin, dst.open("wb") as fout:
        for chunk in iter(lambda: fin.read(CHUNK_SIZE), b""):
            h.update(chunk)
            fout.write(chunk)
            written += len(chunk)
    st = src.stat()
    os.utime(dst, ns=(st.st_atime_ns, st.st_mtime_ns))
    return written, h.hexdigest()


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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("staging")
    ap.add_argument("dest")
    ap.add_argument("--ids", default="", help="comma-separated video IDs that must each have one MP4")
    ap.add_argument("--manifest", default="", help="write JSON results here")
    ap.add_argument("--hash", default="auto", choices=("auto", "blake3", "sha256"),
                    help="hash algorithm (default: auto = blake3 if installed, else sha256)")
    a = ap.parse_args(argv)

    try:
        algo = select_algo(a.hash)
    except (RuntimeError, ValueError) as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 2
    if a.hash == "auto" and algo == "sha256":
        print("WARN: blake3 not installed; falling back to sha256", file=sys.stderr)

    st, dst = Path(a.staging), Path(a.dest)
    files = sorted(p for p in st.glob("*.mp4") if p.stat().st_size > 0)
    if not files:
        print(f"FAIL: no non-empty MP4 in {st}")
        return 1

    dst.mkdir(parents=True, exist_ok=True)
    results, ok = [], True
    for p in files:
        out = dst / p.name
        part = out.with_name(out.name + ".part")
        r: dict = {"file": p.name, "hash_algo": algo}
        try:
            if part.exists():
                part.unlink()  # leftover of an interrupted earlier run
            if out.exists():
                src_size = p.stat().st_size
                src_digest = file_hash(p, algo)
                r.update(size=src_size, hash=src_digest, **{algo: src_digest})
                if out.stat().st_size == src_size and file_hash(out, algo) == src_digest:
                    r["action"] = "kept-identical"
                else:
                    r["action"] = "MISMATCH-not-overwritten"
                    r["verified"] = False
                    ok = False
                    results.append(r)
                    print(f"FAIL    {p.name}: destination differs; left untouched", flush=True)
                    continue
                target = out
            else:
                # copy + hash in one pass under a .part name; only a verified copy gets the real name
                src_size, src_digest = copy_and_hash(p, part, algo)
                r.update(size=src_size, hash=src_digest, **{algo: src_digest}, action="copied")
                target = part

            # Always read back the destination file to verify size, hash, and streams
            dsize, ddigest = target.stat().st_size, file_hash(target, algo)
            r["verified"] = dsize == src_size and ddigest == src_digest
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
                  f"{algo}:{src_digest[:16]}  {pr.get('height')}p  {pr.get('duration', 0):.1f}s", flush=True)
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
