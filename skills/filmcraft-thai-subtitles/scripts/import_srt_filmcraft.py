"""Import a Thai SRT into FilmCraft as a styled caption track, then read it back.

Two targets:
  headless : --project "C:/.../job.fcproj"   (file must NOT be open in the app)
  live app : --live [--port 9876]            (app started by filmcraft_control.py launch;
                                              edits appear in the open window, then file.save)

Usage:
  python import_srt_filmcraft.py (--project P | --live) --srt S [--sequence ID]
      [--name "TH Subs"] [--format 16x9|9x16] [--layout 1056x864|608x1312]
      [--anchor top|bottom] [--outline N] [--replace] [--no-save]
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
# FilmCraft cuts everything above the line box, so its default lineSpacing 1.25 loses the top of
# stacked marks ("\u0e19\u0e49\u0e33"). 1.7 still clips 608x1312, 1.8 just fits, 2.0 leaves room (0.21.1).
# A taller line moves the text, so the margins are smaller than the old 0.19 / 0.45 / 0.2974 by
# about (2.0 - 1.25) * size / 1080 / 2, then matched to the pixel on renders. The text stays where it was:
# 608/1312: centered on the 608 seam. 1056/864: text bottom ~37 px above the 1056 seam, above the
# face, not centered.
# 0.683 bottom is clamped by FilmCraft to 0.45 (readback margin 0.449999988) and is unusable.
STYLE = {
    "16x9": {"size": 56, "margin": 0.1706, "anchor": "bottom", "outline": 6, "lineSpacing": 2.0},
    "9x16": {
        "1056x864": {"size": 56, "margin": 0.4302, "anchor": "bottom", "outline": 6, "lineSpacing": 2.0},
        "608x1312": {"size": 46, "margin": 0.2814, "anchor": "top", "outline": 8, "lineSpacing": 2.0},
    },
}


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
    ap.add_argument("--layout", choices=["1056x864", "608x1312"], default="1056x864",
                    help="9:16 layout: 1056x864 (default; bottom 0.4302/size 56/outline 6; text bottom ~37 px above the seam, above the face, not centered) or 608x1312 (top 0.2814/size 46/outline 8; tested centered on the seam); 0.683 bottom is clamped to 0.45")
    ap.add_argument("--anchor", choices=["top", "bottom"], default=None,
                    help="override caption anchor; defaults to the layout (bottom for 1056x864, top for 608x1312)")
    ap.add_argument("--outline", type=float, default=None,
                    help="override outline width; defaults to the layout (6 for 1056x864, 8 for 608x1312)")
    ap.add_argument("--margin", type=float,
                    help="override margin; defaults are 0.1706 (16x9), 0.4302 bottom (1056x864) or 0.2814 top (608x1312)")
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
    if a.format == "9x16":
        st = STYLE["9x16"][a.layout]
    else:
        st = STYLE["16x9"]
    anchor = a.anchor if a.anchor is not None else st["anchor"]
    outline = a.outline if a.outline is not None else st["outline"]
    t.run("captions.setStyle", {
        "track": track, "font": a.font, "fontStyle": a.font_style,
        "size": a.size or st["size"], "color": "#ffffff",
        "outline": outline, "outlineColor": "#000000", "background": False,
        "anchor": anchor, "align": "center", "lineSpacing": st["lineSpacing"],
        "margin": a.margin if a.margin is not None else st["margin"]}, save=save)
    saved = None
    if a.live and not a.no_save:
        saved = t.run("file.save")  # saves the app's open project to its own path

    got_t = next(x for x in t.run("captions.list")["tracks"] if x["id"] == track)
    got = len(got_t["captions"])
    style_want = {"font": a.font, "size": a.size or st["size"],
                  "margin": a.margin if a.margin is not None else st["margin"],
                  "anchor": anchor, "outline": outline, "lineSpacing": st["lineSpacing"]}
    got_style = got_t["style"]
    style_ok = (got_style.get("font") == a.font
                and abs(got_style.get("size", 0) - style_want["size"]) < 0.01
                and abs(got_style.get("margin", -1) - style_want["margin"]) < 0.001
                and got_style.get("anchor") == style_want["anchor"]
                and abs(got_style.get("outline", -1) - style_want["outline"]) < 0.01
                and abs(got_style.get("lineSpacing", 0) - style_want["lineSpacing"]) < 0.01)
    print(json.dumps({"target": a.project or f"live:{a.port}", "sequence": res["sequence"],
                      "track": track, "label": got_t["label"], "srt_cues": want, "imported": got,
                      "warnings": res.get("warnings"), "font": got_style.get("font"),
                      "style": style_want, "readback_style": {k: got_style.get(k) for k in ("font", "size", "margin", "anchor", "outline", "lineSpacing")},
                      "saved": (saved or {}).get("path") if a.live else (a.project if save else None)},
                     ensure_ascii=False))
    if got != want or not style_ok:
        print("FAIL: readback mismatch", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
