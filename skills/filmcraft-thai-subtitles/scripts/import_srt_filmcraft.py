"""Import a Thai SRT into FilmCraft as a styled caption track, then read it back.

Two targets:
  headless : --project "C:/.../job.fcproj"   (file must NOT be open in the app)
  live app : --live [--port 9876]            (app started by filmcraft_control.py launch;
                                              edits appear in the open window, then file.save)

Usage:
  python import_srt_filmcraft.py (--project P | --live) --srt S [--sequence ID]
      [--name "TH Subs"] [--format 16x9|9x16] [--replace] [--no-save]
      [--font Mitr --font-style Bold --size N --margin F]

Steps: (open sequence) -> refuse if a track named --name exists (exit 3) unless
--replace -> captions.import -> captions.setStyle -> captions.list readback
(count == SRT cue count, font set) -> save. Exit 0 ok, 3 track exists, 1 failure.
Live mode reads the token from FILMCRAFT_CONTROL_TOKEN or the token file that
filmcraft_control.py writes.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CLI = os.environ.get("FILMCRAFT_CLI", r"C:\Program Files\FilmCraft\filmcraft-cli.exe")
TOKEN_FILE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "hermes" / "filmcraft-control-token"
# Current shared-project style, read back from katy404_day46.fcproj:
# Mitr Bold size 56 in both formats; 0.45 is the seam margin for the standard 1056/864 layout (0.683 for 608/1312).
STYLE = {"16x9": {"size": 56, "margin": 0.19}, "9x16": {"size": 56, "margin": 0.45}}


class Target:
    def __init__(self, project=None, port=None):
        self.project, self.port = project, port
        self.env = dict(os.environ)
        if port is not None and not self.env.get("FILMCRAFT_CONTROL_TOKEN"):
            if not TOKEN_FILE.is_file():
                sys.exit(f"no control token: run filmcraft_control.py launch first ({TOKEN_FILE})")
            self.env["FILMCRAFT_CONTROL_TOKEN"] = TOKEN_FILE.read_text().strip()

    def run(self, cmd_id, params=None, save=False):
        args = [CLI]
        if self.port is not None:
            args += ["--bridge", f"127.0.0.1:{self.port}"]
        args += ["exec", cmd_id]
        if params is not None:
            args.append(json.dumps(params, ensure_ascii=False))
        if self.project:
            args += ["--project", self.project] + (["--save"] if save else [])
        args.append("--compact")
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", env=self.env)
        if r.returncode != 0:
            sys.exit(f"FAIL {cmd_id}: {r.stderr.strip() or r.stdout.strip()}")
        out = r.stdout.strip()
        return json.loads(out) if out else None


def srt_cues(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    return len(re.findall(r"\d+:\d\d:\d\d[,.]\d{3}\s*-->", text))


def main():
    ap = argparse.ArgumentParser()
    where = ap.add_mutually_exclusive_group(required=True)
    where.add_argument("--project")
    where.add_argument("--live", action="store_true")
    ap.add_argument("--port", type=int, default=int(os.environ.get("FILMCRAFT_CONTROL_PORT", 9876)))
    ap.add_argument("--srt", required=True)
    ap.add_argument("--sequence", type=int)
    ap.add_argument("--name", default="TH Subs")
    ap.add_argument("--format", choices=list(STYLE), default="16x9")
    ap.add_argument("--replace", action="store_true")
    ap.add_argument("--no-save", action="store_true")
    ap.add_argument("--font", default="Mitr")
    ap.add_argument("--font-style", default="Bold")
    ap.add_argument("--size", type=float,
                    help="override text size; channel default is 56 in both formats")
    ap.add_argument("--margin", type=float,
                    help="override margin; channel defaults are 0.19 (16x9) and the 0.45 seam margin for 9x16 standard (0.683 for 608/1312)")
    a = ap.parse_args()

    srt = str(Path(a.srt).resolve())
    if not Path(srt).is_file():
        sys.exit("srt not found")
    if a.project:
        proj = str(Path(a.project).resolve())
        if not Path(proj).is_file():
            sys.exit("project not found")
        t = Target(project=proj)
    else:
        t = Target(port=a.port)
    save = not a.no_save and a.project is not None  # headless: save every step
    want = srt_cues(srt)

    if a.sequence is not None:
        t.run("sequence.open", {"item": a.sequence}, save=save)
    tracks = t.run("captions.list")["tracks"]
    same = [x for x in tracks if x.get("name") == a.name]
    if same and not a.replace:
        print(f"EXISTS: caption track '{a.name}' id={same[0]['id']} -- use --replace")
        sys.exit(3)
    for x in same:
        t.run("captions.deleteTrack", {"track": x["id"]}, save=save)

    res = t.run("captions.import", {"path": srt, "name": a.name, "language": "th"}, save=save)
    track = res["track"]
    st = STYLE[a.format]
    t.run("captions.setStyle", {
        "track": track, "font": a.font, "fontStyle": a.font_style,
        "size": a.size or st["size"], "color": "#ffffff", "outline": 6,
        "outlineColor": "#000000", "background": False, "anchor": "bottom",
        "align": "center", "margin": a.margin if a.margin is not None else st["margin"]}, save=save)
    saved = None
    if a.live and not a.no_save:
        saved = t.run("file.save")  # saves the app's open project to its own path

    got_t = next(x for x in t.run("captions.list")["tracks"] if x["id"] == track)
    got = len(got_t["captions"])
    print(json.dumps({"target": a.project or f"live:{a.port}", "sequence": res["sequence"],
                      "track": track, "label": got_t["label"], "srt_cues": want, "imported": got,
                      "warnings": res.get("warnings"), "font": got_t["style"].get("font"),
                      "saved": (saved or {}).get("path") if a.live else (a.project if save else None)},
                     ensure_ascii=False))
    if got != want or got_t["style"].get("font") != a.font:
        print("FAIL: readback mismatch", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
