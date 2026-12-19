#!/usr/bin/env python3
"""Summarize a FilmCraft .fcproj per sequence, or write a copy with another active sequence.

Read-only on the input file. Shows, per sequence: frame size/fps/length, each track's
name and clip count, the distinct transform/crop/audio settings on its clips, BGM fades
and caption tracks (font, size, outline, margin, cue count, first/last cue). Use it to
read a finished day as the reference, to diff a rebuild against it, and to check a
project before export.

Headless `render`/`export` act on the project's active sequence (`view.active_sequence`).
`--active` writes a COPY with that sequence active so either aspect can be rendered or
exported without touching the original.

Usage:
  python fc_day_inspect.py P.fcproj [--json]
  python fc_day_inspect.py P.fcproj --active "Main 16x9" --copy C:/.../P_16x9.fcproj
Exit: 0 ok, 2 bad input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

TPS = 254_016_000_000
QUIET = {"opacity": {"opacity": 100.0}, "time_remap": {"speed": 100.0}}
KEEP = {"motion": ("scale", "position"), "crop": ("left", "right", "top", "bottom"),
        "volume": ("level",), "dynamics_rack": ("comp_threshold", "comp_ratio", "comp_makeup",
                                                "lim_threshold", "output")}


def val(v):
    x = v.get("value") if isinstance(v, dict) else v
    if isinstance(x, dict) and len(x) == 1:
        k, y = next(iter(x.items()))
        if k == "Vec2":
            return [round(y["x"], 1), round(y["y"], 1)]
        return round(y, 3) if isinstance(y, float) else y
    return x


def effects(clip):
    out = []
    for e in clip.get("effects", []):
        name, params = e["effect"], {k: val(p) for k, p in e.get("params", {}).items()}
        if name in QUIET and all(params.get(k) == d for k, d in QUIET[name].items()):
            continue
        if name in ("channel_volume", "panner"):
            continue
        if name in KEEP:
            params = {k: params[k] for k in KEEP[name] if k in params}
        out.append(f"{name}{json.dumps(params, separators=(',', ':'))}")
    if clip.get("gain_db"):
        out.append(f"gain{clip['gain_db']:+g}dB")
    return " ".join(out) or "-"


def summarize(doc: dict) -> dict:
    items = doc["project"]["items"]
    res = {"active_sequence": doc.get("view", {}).get("active_sequence"), "sequences": {}}
    for sid, it in items.items():
        kind = it.get("kind")
        if not isinstance(kind, dict) or "Sequence" not in kind:
            continue
        s, st = kind["Sequence"], kind["Sequence"]["settings"]
        fr = st["frame_rate"]
        fps = fr["num"] / fr["den"]
        tracks, end = [], 0
        for group, tag in (("video_tracks", "V"), ("audio_tracks", "A")):
            for n, tr in enumerate(s.get(group, []), 1):
                fx = {}
                for c in tr["items"]:
                    end = max(end, c["start"] + c["duration"])
                    fx.setdefault(effects(c), []).append(round(c["start"] / TPS, 3))
                row = {"track": f"{tag}{n}", "name": tr["name"], "clips": len(tr["items"]),
                       "settings": [{"fx": k, "starts_s": v} for k, v in fx.items()]}
                fades = [f"{t['effect']['effect']} {round(t['duration'] / TPS * fps)}f "
                         f"{'in' if t.get('from') is None else 'out'}" for t in tr.get("transitions", [])]
                if fades:
                    row["transitions"] = fades
                tracks.append(row)
        caps = []
        for ct in s.get("caption_tracks", []):
            c, sty = ct["captions"], ct["style"]
            caps.append({"name": ct["name"], "language": ct.get("language"), "enabled": ct.get("enabled"),
                         "cues": len(c), "font": f"{sty.get('font')} {sty.get('font_style')}",
                         "size": sty.get("size"), "outline": sty.get("outline"),
                         "margin": round(sty.get("margin", 0), 3), "anchor": sty.get("anchor"),
                         "first": c[0]["text"] if c else None, "last": c[-1]["text"] if c else None})
        res["sequences"][sid] = {"name": it["name"], "size": f"{st['width']}x{st['height']}", "fps": fps,
                                 "seconds": round(end / TPS, 3), "frames": round(end / TPS * fps),
                                 "tracks": tracks, "captions": caps}
    return res


def print_text(s: dict):
    print(f"active_sequence: {s['active_sequence']}")
    for sid, q in s["sequences"].items():
        print(f"\n[{sid}] {q['name']}  {q['size']} @ {q['fps']:g} fps  {q['seconds']} s ({q['frames']} f)")
        for t in q["tracks"]:
            print(f"  {t['track']:<3} {t['name']!r:<18} clips={t['clips']}" +
                  (f"  fades={t['transitions']}" if t.get("transitions") else ""))
            for row in t["settings"]:
                starts = row["starts_s"]
                more = f" ... (+{len(starts) - 8})" if len(starts) > 8 else ""
                print(f"        {row['fx']}  @ {starts[:8]}{more}")
        for c in q["captions"]:
            print(f"  CAP {c['name']!r} {c['language']} cues={c['cues']} {c['font']} size={c['size']} "
                  f"outline={c['outline']} margin={c['margin']} {c['anchor']} enabled={c['enabled']} "
                  f"first={c['first']!r} last={c['last']!r}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--active", help="sequence id or exact name to make active in --copy")
    ap.add_argument("--copy", help="output path for the copy (required with --active)")
    a = ap.parse_args()
    src = Path(a.project)
    if not src.is_file():
        print(f"not found: {src}", file=sys.stderr)
        return 2
    doc = json.loads(src.read_text(encoding="utf-8-sig"))
    summary = summarize(doc)
    if a.active:
        if not a.copy:
            print("--active needs --copy", file=sys.stderr)
            return 2
        match = [int(k) for k, q in summary["sequences"].items() if a.active in (k, q["name"])]
        if len(match) != 1:
            print(f"no unique sequence {a.active!r}: {[q['name'] for q in summary['sequences'].values()]}",
                  file=sys.stderr)
            return 2
        out = Path(a.copy)
        if out.resolve() == src.resolve():
            print("--copy must differ from the input project", file=sys.stderr)
            return 2
        if out.exists():
            print(f"--copy already exists (choose a new path): {out}", file=sys.stderr)
            return 2
        doc.setdefault("view", {})["active_sequence"] = match[0]
        out.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {out} with active_sequence={match[0]}")
        return 0
    if a.json:
        print(json.dumps(summary, ensure_ascii=False, indent=1))
    else:
        print_text(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
