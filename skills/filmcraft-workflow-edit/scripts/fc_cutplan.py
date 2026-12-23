#!/usr/bin/env python3
"""Build one engaging FilmCraft sequence (16:9 or 9:16) from a JSON cut plan.

Usage:
  python fc_cutplan.py plan.json [--dry-run] [--headless]

The edit runs in the visible FilmCraft window (opened when needed) unless --headless.

Phase 1 creates the sequence and places every segment back to back
(sourceIn/duration, so video and audio stay in sync). Phase 2 applies the
layout (full / fill / stack), punch-in zooms, transitions and a hook title.
Both phases are saved as .jsonl next to the plan as the edit record.
If a phase fails after the sequence was saved, the half-built sequence is
removed again (project.delete) so the fixed plan can be rerun; if that
fails too, the script prints how to remove it by hand. Exit 0 ok, 1 CLI
failure, 2 bad plan or FilmCraft window blocked, 3 sequence name already exists. Stdlib only. Env
FILMCRAFT_CLI overrides the CLI path.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "filmcraft-thai-subtitles" / "scripts"))
import filmcraft_control  # noqa: E402  (shows the edit in the FilmCraft window)

CLI = os.environ.get("FILMCRAFT_CLI", r"C:\Program Files\FilmCraft\filmcraft-cli.exe")
TPS = 254016000000  # FilmCraft ticks per second


LIVE = False


def cli(args):
    r = (filmcraft_control.live_cli(args) if LIVE else
         subprocess.run([CLI, *args], capture_output=True, text=True, encoding="utf-8"))
    return r.returncode, r.stdout, r.stderr


class RunFailed(RuntimeError):
    def __init__(self, message, results):
        super().__init__(message)
        self.results = results


def run_lines(project, lines, record):
    record.write_text("\n".join(json.dumps(l, ensure_ascii=False) for l in lines) + "\n",
                      encoding="utf-8")
    code, out, err = cli(["run", str(record), "--project", project, "--save", "--compact"])
    results = [json.loads(x) for x in out.splitlines() if x.strip().startswith("{")]
    bad = [r for r in results if not r.get("ok")]
    if code != 0 or bad:
        raise RunFailed((out + "\n" + err).strip() or f"filmcraft-cli run exited {code}", results)
    return results


def created_sequence(results):
    for r in results:
        if r.get("id") == "file.newSequence" and r.get("ok") and isinstance(r.get("result"), dict):
            return r["result"].get("sequence")
    return None


def find_sequence(nodes, seq_id):
    for n in nodes:
        if n.get("type") == "Sequence" and n.get("item") == seq_id:
            return True
        if find_sequence(n.get("children") or [], seq_id):
            return True
    return False


def rollback(project, seq_id):
    """Delete the half-built sequence after a failed phase, so a fixed plan is not blocked by exit 3."""
    code, out, err = cli(["inspect", "project", "--project", project, "--compact"])
    if code == 0:
        try:
            nodes = json.loads(out)["root"].get("children", [])
        except (ValueError, KeyError, TypeError):
            nodes = None
        if nodes is not None and not find_sequence(nodes, seq_id):
            # the failed run was not saved, so there is nothing to remove
            print(f"rollback: sequence {seq_id} was not saved; fix the plan and run again", file=sys.stderr)
            return
    code, out, err = cli(["exec", "project.delete", json.dumps({"items": [seq_id]}),
                          "--project", project, "--save", "--compact"])
    if code == 0:
        print(f"rollback: removed sequence {seq_id}; fix the plan and run again", file=sys.stderr)
    else:
        print(f"rollback FAILED: delete sequence {seq_id} by hand (project.delete items=[{seq_id}]) "
              f"before retrying: {(err or out).strip()}", file=sys.stderr)


def clamp_pos(px, py, sc, src_w, src_h, fw, fh, anchor):
    """Keep a scaled source covering the frame (no black edge)."""
    s = sc / 100.0
    ax, ay = anchor
    lo_x, hi_x = fw - (src_w - ax) * s, ax * s
    lo_y, hi_y = fh - (src_h - ay) * s, ay * s
    if lo_x <= hi_x:
        px = min(max(px, lo_x), hi_x)
    if lo_y <= hi_y:
        py = min(max(py, lo_y), hi_y)
    return [round(px, 2), round(py, 2)]


def main():
    global LIVE
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    plan_path = Path(sys.argv[1])
    dry = "--dry-run" in sys.argv
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    project = plan["project"]
    seq = plan["sequence"]
    fw, fh, fps = seq["width"], seq["height"], seq.get("fps", 60)
    src = plan["source"]
    item, sw, sh = src["item"], src["width"], src["height"]
    layout = plan.get("layout", "full")
    segs = plan["segments"]
    if layout not in ("full", "fill", "stack") or not segs:
        print("plan needs layout full|fill|stack and at least one segment", file=sys.stderr)
        return 2

    if not dry and "--headless" not in sys.argv:
        why = filmcraft_control.show(project)
        if why:
            print(f"BLOCKED: {why}", file=sys.stderr)
            return 2
        LIVE = True
    code, out, err = cli(["inspect", "project", "--project", project, "--compact"])
    if code != 0:
        print(err or out, file=sys.stderr)
        return 1
    names = [c.get("name") for c in json.loads(out)["root"].get("children", [])]
    if seq["name"] in names:
        print(f"sequence '{seq['name']}' already exists; rename it in the plan", file=sys.stderr)
        return 3

    # ---- phase 1: sequence + back-to-back placement -------------------------
    layers = 3 if layout == "stack" else 1
    p1 = [{"id": "file.newSequence", "params": {"name": seq["name"], "width": fw,
                                                  "height": fh, "fps": fps}}]
    t = 0.0
    for s in segs:
        dur = round(s["out"] - s["in"], 4)
        for li in range(layers):
            p = {"item": item, "track": f"V{li + 1}", "seconds": round(t, 4), "insert": False,
                 "sourceIn": {"seconds": s["in"]}, "duration": {"seconds": dur}}
            if li:
                p["audio"] = False
            p1.append({"id": "timeline.place", "params": p})
        s["_start"] = t
        t += dur
    stem = plan_path.with_suffix("")
    rec1 = Path(f"{stem}_{seq['name'].replace(' ', '_')}_1_place.jsonl")
    if dry:
        print("\n".join(json.dumps(l, ensure_ascii=False) for l in p1))
        print(f"# total {t:.2f}s, {len(segs)} segments, layout {layout}")
        return 0
    try:
        res = run_lines(project, p1, rec1)
    except RunFailed as e:
        print(e, file=sys.stderr)
        made = created_sequence(e.results)
        if made is not None:
            rollback(project, made)
        return 1
    seq_id = created_sequence(res)
    placed = [r["result"]["clips"] for r in res if r["id"] == "timeline.place"]
    for i, s in enumerate(segs):
        s["_clips"] = [placed[i * layers + li][0] for li in range(layers)]  # video clip ids

    # ---- phase 2: layout, punch-ins, transitions, hook ----------------------
    p2 = []
    centre = [sw / 2, sh / 2]

    def sp(clip, param, value, effect="motion", at=None):
        p = {"clip": clip, "effect": effect, "param": param, "value": value}
        if at is not None:
            p.update(time=int(round(at * TPS)), keyframe=True)
        p2.append({"id": "effects.setParam", "params": p})

    st = plan.get("stack", {})
    for s in segs:
        c = s["_clips"]
        if layout == "full":
            base_sc = fw / sw * 100
            base_pos = [fw / 2, fh / 2]
            main = c[0]
        elif layout == "fill":
            base_sc = fh / sh * 100
            fx = s.get("focus_x", plan.get("fill_focus_x", sw / 2))
            base_pos = clamp_pos(fw / 2 - (fx - sw / 2) * base_sc / 100, fh / 2,
                                 base_sc, sw, sh, fw, fh, centre)
            main = c[0]
        else:  # stack: blurred fill bg, game band, avatar crop panel
            p2.append({"id": "clip.fillFrame", "params": {"clips": [c[0]]}})
            p2.append({"id": "effects.apply", "params": {"clips": [c[0]], "effect": "gaussian_blur"}})
            sp(c[0], "blurriness", st.get("blur", 60), effect="gaussian_blur")
            sp(c[1], "scale", fw / sw * 100)
            sp(c[1], "position", [fw / 2, st.get("game_y", 620)])
            crop = st.get("avatar_crop", {"left": 65, "top": 45, "right": 0, "bottom": 0})
            p2.append({"id": "effects.apply", "params": {"clips": [c[2]], "effect": "rounded_crop"}})
            for k in ("left", "top", "right", "bottom"):
                if crop.get(k):
                    sp(c[2], k, crop[k], effect="rounded_crop")
            sp(c[2], "radius", st.get("radius", 40), effect="rounded_crop")
            ax = sw * (crop.get("left", 0) + (100 - crop.get("right", 0))) / 200
            ay = sh * (crop.get("top", 0) + (100 - crop.get("bottom", 0))) / 200
            sp(c[2], "anchor", [round(ax, 2), round(ay, 2)])
            base_sc = st.get("avatar_scale", 150)
            base_pos = [fw / 2, st.get("avatar_y", 1420)]
            main = c[2]
        sp(main, "scale", round(base_sc, 4))
        sp(main, "position", base_pos)
        punch = s.get("punch")
        if punch:
            t0 = s["_start"]
            t1 = t0 + s.get("punch_seconds", 0.25)
            sc1 = round(base_sc * punch, 4)
            pos1 = base_pos
            if s.get("focus") and layout != "stack":
                f = s["focus"]
                pos1 = clamp_pos(fw / 2 - (f[0] - sw / 2) * sc1 / 100,
                                 fh / 2 - (f[1] - sh / 2) * sc1 / 100, sc1, sw, sh, fw, fh, centre)
            sp(main, "scale", round(base_sc, 4), at=t0)
            sp(main, "position", base_pos, at=t0)
            sp(main, "scale", sc1, at=t1)
            sp(main, "position", pos1, at=t1)
        if s.get("transition"):
            for vc in c:
                p2.append({"id": "sequence.applyVideoTransition", "params": {
                    "clip": vc, "effect": s["transition"], "frames": s.get("transition_frames", 12),
                    "edge": "in", "align": "center"}})

    hook = plan.get("hook")
    if hook:
        y = hook.get("y", 200 if fh <= fw else 260)
        p2.append({"id": "graphics.newText", "params": {
            "text": hook["text"], "position": [fw / 2, y], "size": hook.get("size", 110),
            "seconds": hook.get("seconds", 3), "track": layers, "time": 0}})
    rec2 = Path(f"{stem}_{seq['name'].replace(' ', '_')}_2_polish.jsonl")
    try:
        res2 = run_lines(project, p2, rec2)
        if hook:
            gclip = [r["result"]["clip"] for r in res2 if r["id"] == "graphics.newText"][0]
            p3 = [{"id": "graphics.set", "params": {"clip": gclip, "layer": 0, "props": {
                "font": hook.get("font", "Mitr"), "font_style": hook.get("font_style", "Bold"),
                "align": "center", "fill_color": hook.get("color", "#ffe14d"), "stroke": True,
                "stroke_width": hook.get("stroke_width", 10), "shadow": True}}}]
            for sec, val in ((0, 40), (0.1, 112), (0.1667, 100)):  # pop-in
                p3.append({"id": "graphics.set", "params": {"clip": gclip, "layer": 0,
                           "props": {"scale": val}, "time": int(round(sec * TPS)), "keyframe": True}})
            run_lines(project, p3, Path(f"{stem}_{seq['name'].replace(' ', '_')}_3_hook.jsonl"))
    except RunFailed as e:
        print(e, file=sys.stderr)
        if seq_id is not None:
            rollback(project, seq_id)
        return 1
    print(json.dumps({"sequence": seq["name"], "seconds": round(t, 3), "layout": layout,
                      "segments": [{"in": s["in"], "out": s["out"], "clips": s["_clips"]}
                                   for s in segs]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
