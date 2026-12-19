"""Two-layer 9:16 layout in the live FilmCraft app: game on top, VTuber only on the bottom.

Layout (1080x1920): top pane 0..PANE_TOP = game clip (V1), bottom pane PANE_TOP..1920 =
VTuber clip cropped to a source window with the pane's aspect (1080 x (1920-PANE_TOP)),
scaled to fill the full width. Any gaussian_blur fill clip is deleted (no blur layer).

Usage (app started with --control 9876, project open, FILMCRAFT_CONTROL_TOKEN set):
  py -3.13 vertical_two_pane.py plan  --seqs 140,152
  py -3.13 vertical_two_pane.py apply --seqs 140,152 --window 1270,560,1920,1080
Then save: filmcraft-cli exec file.save '{}' --bridge 127.0.0.1:9876

--window is x0,y0,x1,y1 in source pixels (1920x1080 source). Its aspect must equal the
pane aspect (1080/864 = 1.25 for PANE_TOP 1056); the script adjusts y0 to keep it.
"""
import argparse, json, os, subprocess, sys, tempfile

CLI = os.environ.get("FILMCRAFT_CLI", r"C:\Program Files\FilmCraft\filmcraft-cli.exe")
PORT = os.environ.get("FILMCRAFT_CONTROL_PORT", "9876")
BR = ["--bridge", f"127.0.0.1:{PORT}", "--compact"]


def run_lines(lines):
    fd, p = tempfile.mkstemp(suffix=".jsonl"); os.close(fd)
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(l, ensure_ascii=False) for l in lines) + "\n")
    r = subprocess.run([CLI, "run", p] + BR, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0 or '"ok":false' in r.stdout:
        print(r.stdout[-2000:], r.stderr[-2000:]); sys.exit(1)
    return r.stdout


def inspect():
    r = subprocess.run([CLI, "inspect", "sequence"] + BR, capture_output=True, text=True, encoding="utf-8")
    return json.loads(r.stdout)


def sp(cid, eff, param, val):
    return {"id": "effects.setParam", "params": {"clip": cid, "effect": eff, "param": param, "value": val, "keyframe": False}}


def has(it, eff):
    return any(e["effect"] == eff for e in it.get("effects", []))


ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["plan", "apply"])
ap.add_argument("--seqs", required=True)
ap.add_argument("--window", default="1270,560,1920,1080")
ap.add_argument("--pane-top", type=float, default=1056.0)
ap.add_argument("--src", default="1920,1080")
a = ap.parse_args()
SW, SH = (float(v) for v in a.src.split(","))
x0, y0, x1, y1 = (float(v) for v in a.window.split(","))
if not (0 < a.pane_top < 1920):
    sys.exit(f"--pane-top must be between 0 and 1920, got {a.pane_top:g}")
if not (0 <= x0 < x1 <= SW and 0 <= y1 <= SH and SW > 0 and SH > 0):
    sys.exit(f"window {x0:g},{y0:g},{x1:g},{y1:g} must be inside the {SW:g}x{SH:g} source with x0 < x1, y1 <= {SH:g}")
pane_h = 1920.0 - a.pane_top
y0 = y1 - (x1 - x0) * pane_h / 1080.0  # keep pane aspect
if y0 < 0:
    sys.exit(f"window {a.window}: keeping the pane aspect needs y0={y0:.1f} < 0; "
             f"use a window no wider than {y1 * 1080.0 / pane_h:.1f} px or a larger y1")
scale = 1080.0 / (x1 - x0) * 100.0

for s in [int(v) for v in a.seqs.split(",")]:
    run_lines([{"id": "sequence.open", "params": {"item": s}}])
    d = inspect(); assert d["id"] == s
    items = [it for t in d["video"] for it in t["items"] if not it["name"].lower().endswith((".png", ".jpg"))]
    blur = [it["clip"] for it in items if has(it, "gaussian_blur")]
    vt = [it["clip"] for it in items if has(it, "rounded_crop")]
    print(s, d["name"], "blur", blur, "vtuber", vt)
    if a.mode == "plan":
        continue
    if len(vt) != 1:
        sys.exit(f"{s}: expected exactly one VTuber clip with rounded_crop, got {vt}")
    c = vt[0]
    lines = [{"id": "sequence.open", "params": {"item": s}}]
    if blur:
        lines.append({"id": "timeline.delete", "params": {"clips": blur, "ripple": False}})
    lines += [
        sp(c, "rounded_crop", "left", x0 / SW * 100), sp(c, "rounded_crop", "top", y0 / SH * 100),
        sp(c, "rounded_crop", "right", (SW - x1) / SW * 100), sp(c, "rounded_crop", "bottom", (SH - y1) / SH * 100),
        sp(c, "rounded_crop", "radius", 0.0),
        sp(c, "motion", "anchor", [(x0 + x1) / 2, (y0 + y1) / 2]),
        sp(c, "motion", "scale", round(scale, 4)),
        sp(c, "motion", "position", [540.0, a.pane_top + pane_h / 2]),
    ]
    run_lines(lines)
    print("  applied: crop window", (x0, round(y0, 1), x1, y1), "scale", round(scale, 4))
