#!/usr/bin/env python3
"""Highlight candidates -> FilmCraft .jsonl scripts (one sequence per clip). Stdlib only.

  import     --inventory inv.json --candidates cand.json --out import.jsonl [--inspect insp.json]
             [--media-dir <local copies>]
  sequences  --inventory inv.json --candidates cand.json --inspect insp.json --out seq.jsonl
             [--width 1920 --height 1080 --fps 60 --name-format "{title}-{game}-vdo"]
  verify     --candidates cand.json --inspect insp.json

inventory.json: [{"source_id","file","duration_s",...}]  (agent-seacrh-virus-cut work/inventory.py)
candidates.json: [{"id","source_id","start_s","end_s","category","title_th",("game"|"name")?}]
insp.json: output of `filmcraft-cli inspect project --project <p> --compact`.
"""
import argparse, json, pathlib, re, sys

BAD = r'[\\/:*?"<>|]'


def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8-sig"))


def walk(node):
    yield node
    for ch in node.get("children", []) or []:
        yield from walk(ch)


def items(insp, typ):
    return [n for n in walk(insp["root"]) if n.get("type") == typ]


def seq_name(c, fmt):
    if c.get("name"):
        return c["name"]
    title = re.sub(BAD, " ", c["title_th"]).strip()
    game = re.sub(BAD, " ", c.get("game", "")).strip()
    name = fmt.format(title=title, game=game, id=c["id"], category=c.get("category", ""))
    return re.sub(r"-{2,}", "-", name).strip(" -")


def check(cands, inv):
    by_id = {v["source_id"]: v for v in inv}
    errs, seen = [], {}
    for c in cands:
        v = by_id.get(c["source_id"])
        d = c["end_s"] - c["start_s"]
        if v is None:
            errs.append(f"{c['id']}: unknown source_id {c['source_id']}")
            continue
        if not (30 <= d <= 180):
            errs.append(f"{c['id']}: length {d:.1f}s outside 30-180")
        if c["start_s"] < 0 or c["end_s"] > v["duration_s"] + 0.01:
            errs.append(f"{c['id']}: range outside source duration {v['duration_s']}")
        seen.setdefault(c["source_id"], []).append((c["start_s"], c["end_s"], c["id"]))
    for sid, spans in seen.items():
        spans.sort()
        for a, b in zip(spans, spans[1:]):
            if b[0] < a[1]:
                errs.append(f"overlap {a[2]} / {b[2]}")
    if errs:
        sys.exit("candidate check failed:\n  " + "\n  ".join(errs))


def jl(path, rows):
    pathlib.Path(path).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                  encoding="utf-8")
    print(f"wrote {len(rows)} lines -> {path}")


def cmd_import(a):
    inv, cands = load(a.inventory), load(a.candidates)
    check(cands, inv)
    used = sorted({c["source_id"] for c in cands})
    files = {v["source_id"]: v["file"] for v in inv}
    have = set()
    rows = []
    if a.inspect:
        insp = load(a.inspect)
        have = {m["name"] for m in items(insp, "Movie")}
        bins = [n for n in walk(insp["root"]) if n.get("name") == "Footage" and "id" in n and not n.get("type")]
        bin_id = bins[0]["id"] if bins else None
    else:
        bin_id = None
    if a.media_dir:  # FilmCraft cannot open multi-GB files on the Google Drive mount; import local copies
        files = {s: str(pathlib.Path(a.media_dir) / pathlib.Path(f).name) for s, f in files.items()}
        missing = [files[s] for s in used if not pathlib.Path(files[s]).is_file()]
        if missing:
            sys.exit("not in --media-dir:\n  " + "\n  ".join(missing))
    paths = [files[s] for s in used if pathlib.Path(files[s]).name not in have]
    # A run script cannot know the id of a bin it creates, so import into an existing Footage bin
    # or (no Footage bin / no --inspect) into the project root.
    if paths:
        params = {"paths": paths}
        if bin_id is not None:
            params["bin"] = bin_id
        rows.append({"id": "file.import", "params": params})
    jl(a.out, rows)


def cmd_sequences(a):
    inv, cands, insp = load(a.inventory), load(a.candidates), load(a.inspect)
    check(cands, inv)
    files = {v["source_id"]: pathlib.Path(v["file"]).name for v in inv}
    media = {m["name"]: m["item"] for m in items(insp, "Movie")}
    existing = {s["name"] for s in items(insp, "Sequence")}
    rows, skipped = [], 0
    for c in sorted(cands, key=lambda c: c["id"]):
        name = seq_name(c, a.name_format)
        if name in existing:
            skipped += 1
            continue
        fname = files[c["source_id"]]
        if fname not in media:
            sys.exit(f"{c['id']}: media '{fname}' not imported; run the import script first")
        rows.append({"id": "file.newSequence", "params": {
            "name": name, "width": a.width, "height": a.height, "fps": a.fps, "video": 4, "audio": 4}})
        rows.append({"id": "timeline.place", "params": {
            "item": media[fname], "track": "V1", "seconds": 0, "insert": False,
            "sourceIn": {"seconds": round(c["start_s"], 3)},
            "duration": {"seconds": round(c["end_s"] - c["start_s"], 3)}}})
    print(f"skipped {skipped} existing sequence(s)")
    jl(a.out, rows)


def cmd_verify(a):
    cands, insp = load(a.candidates), load(a.inspect)
    have = {s["name"]: s for s in items(insp, "Sequence")}
    bad = 0
    for c in cands:
        name = seq_name(c, a.name_format)
        s = have.get(name)
        want = c["end_s"] - c["start_s"]
        if s is None:
            print(f"MISSING {c['id']} {name}")
            bad += 1
            continue
        got = s.get("duration", 0) / 254016000000
        flag = "OK " if abs(got - want) <= 0.05 else "LEN"
        bad += flag != "OK "
        print(f"{flag} {c['id']} {got:7.2f}s (want {want:7.2f}) {name}")
    print(f"{len(cands) - bad}/{len(cands)} sequences OK")
    sys.exit(1 if bad else 0)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    for n in ("import", "sequences", "verify"):
        s = sub.add_parser(n)
        s.add_argument("--candidates", required=True)
        s.add_argument("--name-format", default="{title}-{game}-vdo")
        if n != "verify":
            s.add_argument("--inventory", required=True)
            s.add_argument("--out", required=True)
        s.add_argument("--inspect", required=(n != "import"))
        if n == "import":
            s.add_argument("--media-dir", help="folder holding local copies of the sources (same names)")
        if n == "sequences":
            s.add_argument("--width", type=int, default=1920)
            s.add_argument("--height", type=int, default=1080)
            s.add_argument("--fps", type=float, default=60)
    a = p.parse_args()
    {"import": cmd_import, "sequences": cmd_sequences, "verify": cmd_verify}[a.cmd](a)


if __name__ == "__main__":
    main()
