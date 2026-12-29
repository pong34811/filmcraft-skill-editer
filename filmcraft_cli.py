"""Dispatch FilmCraft stages without changing their arguments or working directory."""

import json
import os
import shutil
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "skills"
SUBS = ROOT / "filmcraft-thai-subtitles/scripts"
EXPORT = ROOT / "filmcraft-project-export/scripts"
STAGES = {
    "asr": SUBS / "transcribe_two_engine.py",
    "align": SUBS / "build_srt_aligned.py",
    "export": EXPORT / "filmcraft_export_all.py",
    "qc": ROOT / "katy404-series-workflow/scripts/closeout_qc.py",
    "copy": ROOT / "youtube-downloader/scripts/stage_copy_verify.py",
}
USAGE = "fc [--job DIR] {asr,align,export,qc,copy} [script arguments...]"


def requirements(stage):
    modules = {
        "asr": ["numpy", "soundfile", "faster_whisper"],
        "align": [
            "numpy",
            "soundfile",
            "torch",
            "torchaudio",
            "transformers",
            "pythainlp",
        ],
    }
    for module in modules.get(stage, []):
        if find_spec(module) is None:
            raise ValueError(f"Missing {module}. Run uv sync --group {stage}")
    tools = {"asr": ["ffmpeg"], "copy": ["ffprobe"], "export": ["ffprobe"]}
    for tool in tools.get(stage, []):
        if not shutil.which(tool):
            raise ValueError(f"Missing {tool} on PATH")
    if stage == "export":
        cli = (
            os.getenv("FILMCRAFT_CLI")
            or shutil.which("filmcraft-cli")
            or r"C:\Program Files\FilmCraft\filmcraft-cli.exe"
        )
        if not (Path(cli).is_file() or shutil.which(cli)):
            raise ValueError("Set FILMCRAFT_CLI to the FilmCraft CLI executable")


def dispatch(args):
    if args in (["--help"], ["-h"]):
        return 0, None, {"usage": USAGE, "stages": list(STAGES)}
    job = None
    if args[:1] == ["--job"]:
        if len(args) < 3 or not Path(args[1]).is_dir():
            raise ValueError("Expected an existing job directory and stage")
        job, args = args[1], args[2:]
    if not args or args[0] not in STAGES:
        raise ValueError(USAGE)
    stage, *params = args
    script = STAGES[stage]
    if not script.is_file():
        raise ValueError(f"Missing {script.name}")
    if stage == "align" and any(p.startswith("-") for p in params):
        if params in (["-h"], ["--help"]):
            return 0, None, {"usage": "fc align [clip IDs...] (set SUBFIX_DIR)"}
        raise ValueError(
            "align accepts clip IDs only. Set SUBFIX_DIR for the working folder"
        )
    help_only = params in (["-h"], ["--help"])
    if not help_only or stage == "asr":
        requirements(stage)
    cmd = [sys.executable, str(script), *params]
    if job and not help_only:
        timer = EXPORT / "time_stage.py"
        if not timer.is_file():
            raise ValueError("Missing time_stage.py")
        cmd = [sys.executable, str(timer), "--job", job, stage, "--", *cmd]
    child = subprocess.run(cmd, stdout=sys.stderr, check=False).returncode
    code = child if child in (0, 2) else 1
    return code, child, {"stage": stage}


def main():
    try:
        code, child, details = dispatch(sys.argv[1:])
    except (ValueError, OSError) as exc:
        code, child, details = 2, None, {"error": str(exc)}
    print(json.dumps({"exit_code": code, "child_exit_code": child, **details}))
    return code
