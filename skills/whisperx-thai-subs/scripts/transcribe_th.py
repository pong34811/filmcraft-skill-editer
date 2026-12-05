"""Transcribe a clip to Thai subtitles with WhisperX (draft SRT/TXT/JSON).

Usage:
  <whisperx-venv>/Scripts/python.exe transcribe_th.py <clip> --job <name>
      [--model large-v3] [--device cpu|cuda] [--out <dir>] [--hotwords "..."]

Exit codes: 0 ok (SRT written and non-empty), 1 WhisperX failed, 2 bad input.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

SUBS_ROOT = Path(r"C:\Users\pc-server\OpenBot\Shared\filmcraft\subs")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--job", required=True)
    ap.add_argument("--model", default="large-v3")
    ap.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    ap.add_argument("--batch-size", type=int, default=4)
    ap.add_argument("--out")
    ap.add_argument("--hotwords")
    a = ap.parse_args()

    clip = Path(a.clip)
    if not clip.is_file():
        print(f"clip not found: {clip}", file=sys.stderr)
        return 2
    out = Path(a.out) if a.out else SUBS_ROOT / a.job
    out.mkdir(parents=True, exist_ok=True)

    exe = Path(sys.executable).with_name("whisperx.exe")
    cmd = [
        str(exe) if exe.exists() else "whisperx", str(clip),
        "--language", "th", "--no_align",
        "--model", a.model,
        "--device", a.device,
        "--compute_type", "int8" if a.device == "cpu" else "float16",
        "--batch_size", str(a.batch_size),
        "--chunk_size", "6",
        "--output_dir", str(out), "--output_format", "all",
    ]
    if a.hotwords:
        cmd += ["--hotwords", a.hotwords]
    print("running:", " ".join(cmd))
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if subprocess.call(cmd, env=env) != 0:
        return 1

    srt = out / (clip.stem + ".srt")
    if not srt.is_file() or srt.stat().st_size == 0:
        print(f"no SRT written: {srt}", file=sys.stderr)
        return 1
    print(f"ok: {srt}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
