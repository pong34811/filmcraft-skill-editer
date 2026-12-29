#!/usr/bin/env python3
"""Build ONE FilmCraft project with `Main 16x9` + `Short 9x16` from a day plan.

Reproduces the Katy404 Day 46 recipe: shared cut list on V1/A1, avatar zoom beats
(V2 "VTuber Zoom" in 16:9, V4 "VTuber Full" in 9:16), stacked 9:16 layout (game
band on top, avatar band below), pop/whoosh SFX on A2, BGM bed on A3, dialogue
chain on A1, and one Thai SRT styled on both sequences. Python stdlib only. The new
project opens in the visible FilmCraft window and is edited there; when the window is
not available (unsaved work, no control port) or with --headless it is built hidden.

Usage:  python build_fc_day.py PLAN.json [--dry-run] [--headless]
Exit:   0 built + verified, 1 CLI/readback failure, 2 bad plan or missing file,
        3 project already exists (never overwritten; pick a new path or back up
        and remove it yourself).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "filmcraft-thai-subtitles" / "scripts"))
import filmcraft_control  # noqa: E402  (shows the edit in the FilmCraft window)

CLI = os.environ.get("FILMCRAFT_CLI", r"C:\Program Files\FilmCraft\filmcraft-cli.exe")
TPS = 254_016_000_000  # FilmCraft ticks per second
MIN_LINE_SPACING = 1.8  # lowest value that kept every stacked mark in all three caption layouts
SEQ16, SEQ9 = "Main 16x9", "Short 9x16"


class PlanError(Exception):
    pass


def win(p: str) -> str:
    """Native Windows path (FilmCraft rejects MSYS /c/... paths)."""
    return str(Path(p))


LIVE = False


def cli(*args: str) -> str:
    r = (filmcraft_control.live_cli(args) if LIVE else
         subprocess.run([CLI, *args], capture_output=True, text=True, encoding="utf-8"))
    if r.returncode != 0:
        raise RuntimeError(f"filmcraft-cli {' '.join(args[:2])}: {r.stderr.strip() or r.stdout.strip()}")
    return r.stdout


def exec_cmd(proj: str, cmd: str, params: dict | None = None, save: bool = True):
    args = ["exec", cmd]
    if params is not None:
        args.append(json.dumps(params, ensure_ascii=False))
    args += ["--project", proj] + (["--save"] if save else []) + ["--compact"]
    out = cli(*args).strip()
    return json.loads(out) if out else None


def run_batch(proj: str, cmds: list[dict], record: Path, new_project: bool = False):
    record.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in cmds) + "\n", encoding="utf-8")
    where = ["--save-as", proj] if new_project else ["--project", proj, "--save"]
    out = cli("run", str(record), *where, "--compact")
    res = [json.loads(line) for line in out.splitlines() if line.strip().startswith("{")]
    bad = [r for r in res if not r.get("ok")]
    if bad or len(res) != len(cmds):
        raise RuntimeError(f"{record.name}: {len(res)}/{len(cmds)} lines ran, failures: {bad[:3]}")
    return res


def srt_cues(path: str) -> int:
    text = Path(path).read_text(encoding="utf-8-sig")
    return len(re.findall(r"\d+:\d\d:\d\d[,.]\d{3}\s*-->", text))


# ---------------------------------------------------------------- plan + math
def load_plan(path: str) -> dict:
    plan = json.loads(Path(path).read_text(encoding="utf-8"))
    need = ["project", "fps", "source_size", "media", "segments", "focus_ranges", "sfx_events",
            "srt", "layout_16x9", "layout_9x16", "audio", "captions"]
    missing = [k for k in need if k not in plan]
    if missing:
        raise PlanError(f"plan is missing keys: {missing}")
    spacing = plan["captions"].get("lineSpacing")
    if type(spacing) not in (int, float) or not spacing >= MIN_LINE_SPACING:  # "not >=" also refuses NaN
        raise PlanError(f"captions.lineSpacing is {spacing!r}; below {MIN_LINE_SPACING} FilmCraft cuts Thai tone "
                        "marks: set 2.0 with margin_16x9 0.1706 and margin_9x16 0.4302")
    segs = plan["segments"]
    for i, (a, b) in enumerate(segs):
        if b <= a or (i and a < segs[i - 1][1]):
            raise PlanError(f"segments must be increasing, non-overlapping source frames: {segs[i]}")
    total = sum(b - a for a, b in segs)
    for r0, r1, label in plan["focus_ranges"]:
        if not 0 <= r0 < r1 <= total:
            raise PlanError(f"focus range {label} {r0}-{r1} outside 0-{total} record frames")
    for f, key, _db, _mx in plan["sfx_events"]:
        if key not in plan["media"]["sfx"] or not 0 <= f < total:
            raise PlanError(f"sfx event {key}@{f}: unknown key or outside the edit")
    return plan


def map_rec_to_src(segs, r0, r1):
    """Split a record-frame range at cuts -> [(rec_start, src_start, frames)]."""
    out, cur = [], 0
    for s0, s1 in segs:
        a, b = cur, cur + (s1 - s0)
        lo, hi = max(r0, a), min(r1, b)
        if hi > lo:
            out.append((lo, s0 + (lo - a), hi - lo))
        cur = b
    return out


def inside(name, lo, hi, limit):
    if lo < -0.5 or hi > limit + 0.5:
        raise PlanError(f"{name}: visible source {lo:.0f}-{hi:.0f} leaves 0-{limit} (black edge)")


def layout(plan) -> dict:
    W, H = plan["source_size"]
    L16, L9 = plan["layout_16x9"], plan["layout_9x16"]
    # 16:9 zoom: show zoom_box (16:9, source px) full frame.
    x0, y0, x1, y1 = L16["zoom_box"]
    s = 1920.0 / (x1 - x0)
    if abs((y1 - y0) * s - 1080.0) > 1.0:
        raise PlanError("layout_16x9.zoom_box must be 16:9")
    inside("zoom_box x", x0, x1, W)
    inside("zoom_box y", y0, y1, H)
    zoom = {"scale": s * 100.0,
            "position": [960.0 - ((x0 + x1) / 2 - W / 2) * s, 540.0 - ((y0 + y1) / 2 - H / 2) * s]}
    # 9:16 game band: game_box (9:8, source px) fills the top 1080x960 half.
    # two_pane (channel standard): game 1080x1056 on top, VTuber 1080x864 below, no full-screen beats.
    two = bool(L9.get("two_pane"))
    top_h = 1056.0 if two else 960.0
    bot_h = 1920.0 - top_h
    gx0, gy0, gx1, gy1 = L9["game_box"]
    g = 1080.0 / (gx1 - gx0)
    if abs((gy1 - gy0) * g - top_h) > 1.0:
        raise PlanError(f"layout_9x16.game_box must fill 1080x{top_h:.0f} (aspect 1080:{top_h:.0f})")
    game = {"scale": g * 100.0,
            "position": [540.0 - ((gx0 + gx1) / 2 - W / 2) * g, top_h / 2 - ((gy0 + gy1) / 2 - H / 2) * g],
            "crop": {"left": gx0 / W * 100.0, "right": (W - gx1) / W * 100.0,
                     "top": gy0 / H * 100.0, "bottom": (H - gy1) / H * 100.0}}
    # 9:16 avatar band: bottom of the source, centred on avatar_cx, fills the bottom half.
    cx, sb, sf = L9["avatar_cx"], L9["bottom_scale"], L9.get("full_scale", 0)
    band = bot_h / sb
    inside("avatar bottom x", cx - 540.0 / sb, cx + 540.0 / sb, W)
    sy = H - band / 2.0
    bottom = {"scale": sb * 100.0, "position": [540.0 - (cx - W / 2) * sb, (top_h + bot_h / 2) - (sy - H / 2) * sb],
              "crop_top": (H - band) / H * 100.0}
    if two:
        return {"zoom16": zoom, "game9": game, "bottom9": bottom, "full9": None}
    # 9:16 full-screen avatar for focus beats (bottom-aligned).
    inside("avatar full x", cx - 540.0 / sf, cx + 540.0 / sf, W)
    if 1920.0 / sf > H + 0.5:
        raise PlanError("layout_9x16.full_scale too small: avatar does not fill 1920 px height")
    syf = H - (1920.0 / sf) / 2.0
    full = {"scale": sf * 100.0, "position": [540.0 - (cx - W / 2) * sf, 960.0 - (syf - H / 2) * sf]}
    return {"zoom16": zoom, "game9": game, "bottom9": bottom, "full9": full}


# ---------------------------------------------------------------- commands
def place(item, track, rec_f, src_f, dur_f, tpf, video=True, audio=False, audio_track=None):
    p = {"item": item, "track": track, "time": rec_f * tpf, "sourceIn": src_f * tpf,
         "duration": dur_f * tpf, "insert": False, "video": video, "audio": audio}
    if audio_track:
        p["audioTrack"] = audio_track
    return {"id": "timeline.place", "params": p}


def audio_place(plan, ids, total, tpf):
    cmds = []
    for f, key, _db, max_f in sorted(plan["sfx_events"]):
        dur = min(max_f, total - f)
        if dur > 0:
            cmds.append({"id": "timeline.place", "params": {
                "item": ids[key], "track": "A2", "time": f * tpf, "sourceIn": 0,
                "duration": dur * tpf, "insert": False, "video": False, "audio": True}})
    cmds.append({"id": "timeline.place", "params": {
        "item": ids["bgm"], "track": "A3", "time": 0, "sourceIn": 0, "duration": total * tpf,
        "insert": False, "video": False, "audio": True}})
    return cmds


def audio_mix(plan, a1, a2_items, a3):
    A = plan["audio"]
    cmds = [
        {"id": "timeline.setTrack", "params": {"track": "A1", "name": "Dialogue"}},
        {"id": "timeline.setTrack", "params": {"track": "A2", "name": "SFX"}},
        {"id": "timeline.setTrack", "params": {"track": "A3", "name": "BGM"}},
        {"id": "clip.audioGain", "params": {"clips": a1, "mode": "set", "db": A["dialogue_gain_db"]}},
        {"id": "effects.apply", "params": {"clips": a1, "effect": "dynamics_rack"}},
    ]
    rack = [("comp_on", True), ("comp_threshold", A["comp_threshold"]), ("comp_ratio", A["comp_ratio"]),
            ("comp_makeup", A["comp_makeup"]), ("lim_on", True), ("lim_threshold", A["lim_threshold"]),
            ("output", A["output"])]
    for c in a1:
        cmds += [{"id": "effects.setParam", "params": {"clip": c, "effect": "dynamics_rack",
                                                        "param": k, "value": v}} for k, v in rack]
    gain_at = {f: db for f, _k, db, _m in plan["sfx_events"]}
    for it in a2_items:
        cmds.append({"id": "effects.setParam", "params": {"clip": it["clip"], "effect": "volume",
                                                           "param": "level", "value": gain_at[it["startFrame"]]}})
    bgm = a3[0]
    cmds += [
        {"id": "effects.setParam", "params": {"clip": bgm, "effect": "volume", "param": "level", "value": A["bgm_db"]}},
        {"id": "sequence.applyAudioTransition", "params": {"clip": bgm, "effect": "constant_power",
                                                           "frames": A["bgm_fade_in_frames"], "edge": "in"}},
        {"id": "sequence.applyAudioTransition", "params": {"clip": bgm, "effect": "constant_power",
                                                           "frames": A["bgm_fade_out_frames"], "edge": "out"}},
    ]
    return cmds


def motion(c, scale, pos):
    return [{"id": "effects.setParam", "params": {"clip": c, "effect": "motion", "param": "scale", "value": scale}},
            {"id": "effects.setParam", "params": {"clip": c, "effect": "motion", "param": "position", "value": pos}}]


def clips_of(seq, kind, idx):
    return seq[kind][idx]["items"] if idx < len(seq[kind]) else []


def build_16x9(proj, rec_dir, stem, plan, seq_id, src, ids, lay, tpf):
    exec_cmd(proj, "sequence.open", {"item": seq_id})
    segs, cmds, cur = plan["segments"], [], 0
    for s0, s1 in segs:
        cmds.append(place(src, "V1", cur, s0, s1 - s0, tpf, audio=True, audio_track="A1"))
        cur += s1 - s0
    total = cur
    for r0, r1, _label in plan["focus_ranges"]:
        for rec, s, dur in map_rec_to_src(segs, r0, r1):
            cmds.append(place(src, "V2", rec, s, dur, tpf))
    cmds += audio_place(plan, ids, total, tpf)
    run_batch(proj, cmds, rec_dir / f"{stem}_16x9_place.jsonl")

    seq = json.loads(cli("inspect", "sequence", "--project", proj, "--compact"))
    v1 = [i["clip"] for i in clips_of(seq, "video", 0)]
    v2 = [i["clip"] for i in clips_of(seq, "video", 1)]
    a1 = [i["clip"] for i in clips_of(seq, "audio", 0)]
    a2 = clips_of(seq, "audio", 1)
    a3 = [i["clip"] for i in clips_of(seq, "audio", 2)]
    fx = [{"id": "timeline.setTrack", "params": {"track": "V1", "name": "Gameplay"}},
          {"id": "timeline.setTrack", "params": {"track": "V2", "name": "VTuber Zoom"}},
          {"id": "clip.fitToFrame", "params": {"clips": v1}}]
    for c in v2:
        fx += motion(c, lay["zoom16"]["scale"], lay["zoom16"]["position"])
    fx += audio_mix(plan, a1, a2, a3)
    run_batch(proj, fx, rec_dir / f"{stem}_16x9_fx.jsonl")
    return total


def build_9x16(proj, rec_dir, stem, plan, seq_id, src, ids, lay, tpf):
    exec_cmd(proj, "sequence.open", {"item": seq_id})
    segs, cmds, cur = plan["segments"], [], 0
    for s0, s1 in segs:
        cmds.append(place(src, "V1", cur, s0, s1 - s0, tpf, audio=True, audio_track="A1"))
        cmds.append(place(src, "V3", cur, s0, s1 - s0, tpf))
        cur += s1 - s0
    total, v4 = cur, "new"
    for r0, r1, _label in ([] if lay["full9"] is None else plan["focus_ranges"]):
        for rec, s, dur in map_rec_to_src(segs, r0, r1):
            cmds.append(place(src, v4, rec, s, dur, tpf))
            v4 = "V4"
    cmds += audio_place(plan, ids, total, tpf)
    run_batch(proj, cmds, rec_dir / f"{stem}_9x16_place.jsonl")

    seq = json.loads(cli("inspect", "sequence", "--project", proj, "--compact"))
    v1 = [i["clip"] for i in clips_of(seq, "video", 0)]
    v3 = [i["clip"] for i in clips_of(seq, "video", 2)]
    v4c = [i["clip"] for i in clips_of(seq, "video", 3)]
    a1 = [i["clip"] for i in clips_of(seq, "audio", 0)]
    a2 = clips_of(seq, "audio", 1)
    a3 = [i["clip"] for i in clips_of(seq, "audio", 2)]
    fx = [{"id": "timeline.setTrack", "params": {"track": "V1", "name": "Game Top"}},
          {"id": "timeline.setTrack", "params": {"track": "V2", "name": "REACTIONS"}},
          {"id": "timeline.setTrack", "params": {"track": "V3", "name": "VTuber Bottom"}}]
    if v4c:
        fx.append({"id": "timeline.setTrack", "params": {"track": "V4", "name": "VTuber Full"}})
    g, b, f = lay["game9"], lay["bottom9"], lay["full9"]
    fx.append({"id": "effects.apply", "params": {"clips": v1, "effect": "crop"}})
    for c in v1:
        fx += motion(c, g["scale"], g["position"])
        fx += [{"id": "effects.setParam", "params": {"clip": c, "effect": "crop", "param": k, "value": v}}
               for k, v in g["crop"].items()]
    fx.append({"id": "effects.apply", "params": {"clips": v3, "effect": "crop"}})
    for c in v3:
        fx += motion(c, b["scale"], b["position"])
        fx.append({"id": "effects.setParam", "params": {"clip": c, "effect": "crop", "param": "top",
                                                        "value": b["crop_top"]}})
    for c in v4c:
        fx += motion(c, f["scale"], f["position"])
    fx += audio_mix(plan, a1, a2, a3)
    run_batch(proj, fx, rec_dir / f"{stem}_9x16_fx.jsonl")
    return total


def captions(proj, plan, seq_id, margin):
    C = plan["captions"]
    exec_cmd(proj, "sequence.open", {"item": seq_id})
    for t in exec_cmd(proj, "captions.list", save=False)["tracks"]:
        if t.get("name") == C["name"]:  # replace = delete, never just disable
            exec_cmd(proj, "captions.deleteTrack", {"track": t["id"]})
    res = exec_cmd(proj, "captions.import", {"path": win(plan["srt"]), "name": C["name"], "language": "th"})
    track = res["track"]
    exec_cmd(proj, "captions.setStyle", {
        "track": track, "font": C["font"], "fontStyle": C["fontStyle"], "size": C["size"],
        "color": "#ffffff", "outline": C["outline"], "outlineColor": "#000000", "background": False,
        "anchor": "bottom", "align": "center", "margin": margin,
        "lineSpacing": C["lineSpacing"]})
    return track


# ---------------------------------------------------------------- readback
def readback(proj, plan, seqs, focus_pieces, n_sfx, cues):
    C, report, ok = plan["captions"], {}, True
    n = len(plan["segments"])
    expect = {SEQ16: {"video": [n, focus_pieces], "audio": [n, n_sfx, 1], "margin": C["margin_16x9"]},
              SEQ9: {"video": [n, 0, n] + ([focus_pieces] if focus_pieces and not plan["layout_9x16"].get("two_pane") else []),
                     "audio": [n, n_sfx, 1],
                     "margin": C["margin_9x16"]}}
    for name in (SEQ9, SEQ16):  # finish on Main 16x9 (landscape first)
        exec_cmd(proj, "sequence.open", {"item": seqs[name]})
        seq = json.loads(cli("inspect", "sequence", "--project", proj, "--compact"))
        st = seq["settings"]
        got_v = [len(t["items"]) for t in seq["video"]]
        got_a = [len(t["items"]) for t in seq["audio"]]
        tracks = [t for t in exec_cmd(proj, "captions.list", save=False)["tracks"] if t.get("name") == C["name"]]
        e = expect[name]
        row = {"size": f"{st.get('width')}x{st.get('height')}", "frames": seq.get("durationFrames"),
               "video_clips": got_v, "audio_clips": got_a,
               "video_tracks": [t["name"] for t in seq["video"]],
               "caption_tracks": len(tracks)}
        if tracks:
            t = tracks[0]
            row.update(cues=len(t["captions"]), font=t["style"].get("font"), caption_size=t["style"].get("size"),
                       margin=round(t["style"].get("margin", 0), 3), line_spacing=t["style"].get("lineSpacing"))
        good = (got_v[:len(e["video"])] == e["video"] and got_a[:3] == e["audio"] and len(tracks) == 1
                and row.get("cues") == cues and row.get("caption_size") == C["size"]
                and abs(row.get("margin", -1) - e["margin"]) < 0.005
                and abs((row.get("line_spacing") or 0) - C["lineSpacing"]) < 0.01)
        row["ok"] = good
        ok &= good
        report[name] = row
    return ok, report


def main() -> int:
    global LIVE
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--dry-run", action="store_true", help="validate + print the layout math, write nothing")
    ap.add_argument("--headless", action="store_true", help="do not show the edit in the FilmCraft window")
    a = ap.parse_args()
    try:
        plan = load_plan(a.plan)
        lay = layout(plan)
    except (PlanError, KeyError, ValueError, OSError) as e:
        print(f"BAD PLAN: {e}", file=sys.stderr)
        return 2
    proj = win(plan["project"])
    media = plan["media"]
    files = [media["source"], media["bgm"], *media["sfx"].values(), plan["srt"]]
    missing = [p for p in files if not Path(p).is_file()]
    if missing:
        print(f"MISSING: {missing}", file=sys.stderr)
        return 2
    segs = plan["segments"]
    total = sum(b - c for c, b in segs)
    pieces = sum(len(map_rec_to_src(segs, r0, r1)) for r0, r1, _ in plan["focus_ranges"])
    n_sfx = sum(1 for f, _k, _d, m in plan["sfx_events"] if min(m, total - f) > 0)
    cues = srt_cues(plan["srt"])
    summary = {"project": proj, "record_frames": total, "seconds": round(total / plan["fps"], 3),
               "segments": len(segs), "focus_pieces": pieces, "sfx": n_sfx, "srt_cues": cues, "layout": lay}
    if a.dry_run:
        print(json.dumps(summary, ensure_ascii=False, indent=1))
        return 0
    if Path(proj).exists():
        print(f"EXISTS: {proj} -- not overwritten", file=sys.stderr)
        return 3

    tpf = TPS // plan["fps"]
    rec_dir = Path(plan.get("records_dir") or Path(proj).parent)
    rec_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(proj).stem
    try:
        fps = float(plan["fps"])
        run_batch(proj, [
            {"id": "file.newBin", "params": {"name": "Footage"}},
            {"id": "file.import", "params": {"paths": [win(p) for p in files[:-1]], "bin": 1}},
            {"id": "file.newSequence", "params": {"name": SEQ16, "width": 1920, "height": 1080, "fps": fps}},
            {"id": "file.newSequence", "params": {"name": SEQ9, "width": 1080, "height": 1920, "fps": fps}},
        ], rec_dir / f"{stem}_setup.jsonl", new_project=True)
        if not a.headless:
            why = filmcraft_control.show(proj)
            LIVE = why is None
            if why:
                print(f"NOT VISIBLE, building hidden: {why}", file=sys.stderr)
        info = json.loads(cli("inspect", "project", "--project", proj, "--compact"))
        kids = info["root"]["children"]
        footage = next(c for c in kids if "children" in c)
        by_name = {it["name"]: it["item"] for it in footage["children"]}
        src = by_name[Path(media["source"]).name]
        ids = {"bgm": by_name[Path(media["bgm"]).name]}
        ids.update({k: by_name[Path(v).name] for k, v in media["sfx"].items()})
        seqs = {c["name"]: c["item"] for c in kids if c.get("type") == "Sequence"}

        build_16x9(proj, rec_dir, stem, plan, seqs[SEQ16], src, ids, lay, tpf)
        build_9x16(proj, rec_dir, stem, plan, seqs[SEQ9], src, ids, lay, tpf)
        C = plan["captions"]
        captions(proj, plan, seqs[SEQ16], C["margin_16x9"])
        captions(proj, plan, seqs[SEQ9], C["margin_9x16"])
        ok, report = readback(proj, plan, seqs, pieces, n_sfx, cues)
    except (RuntimeError, KeyError, StopIteration, json.JSONDecodeError) as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    summary.pop("layout")
    summary["sequences"] = report
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if not ok:
        print("FAIL: readback mismatch", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
