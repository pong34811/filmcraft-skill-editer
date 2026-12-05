"""Build short, audio-synced Thai cues from WhisperX character alignment.

Input : WhisperX JSON made with --align_model <Thai wav2vec2> --return_char_alignments
Output: SRT (UTF-8 BOM, CRLF) + JSON report.

Rules (short-clip house style, all overridable):
  * <= --max-chars Thai/Latin glyphs per cue (default 14), Thai words never split
    mid-word (PyThaiNLP deepcut + custom lexicon), spaces only next to Latin;
  * new cue at every audible pause >= --pause s between words (default 0.25);
  * cue shows from the first aligned char to the last, clamped to
    [--min-sec, --max-sec] (0.5 / 1.8) and never into the next cue (2-frame gap);
  * stretched characters (aligner gives one char a long span over a pause) are
    capped at --max-char-sec (0.35) so a cue does not linger over silence.
Spelling fixes (--fix old=new, repeatable) keep the aligned span of the replaced text.

Usage (PyThaiNLP + deepcut interpreter):
  python whisperx_short_srt.py wx.json out.srt report.json [--fps 60] [--end-frame N]
         [--max-chars 14] [--max-sec 1.8] [--min-sec 0.5] [--pause 0.25]
         [--fix "หงุดหยิด=หงุดหงิด" ...] [--term Wukong ...]
"""
import argparse
import json
import re
from pathlib import Path

from pythainlp.tokenize import word_tokenize
from pythainlp.util import Trie

COUNTED = re.compile(r"[\u0e00-\u0e7f0-9A-Za-z]")
LATIN = re.compile(r"[A-Za-z0-9]")
THAI_SPACE = re.compile(r"(?<=[\u0e00-\u0e7f])\s+(?=[\u0e00-\u0e7f])")


def count(text):
    return len(COUNTED.findall(text))


def join(tokens):
    out = ""
    for t in tokens:
        v = t["text"].strip()
        if not v:
            continue
        if out and (LATIN.search(out[-1]) or LATIN.search(v[0])):
            out += " "
        out += v
    return THAI_SPACE.sub("", out)


def apply_fixes(text, chars, fixes):
    for old, new in fixes:
        pos = 0
        while (i := text.find(old, pos)) >= 0:
            span = chars[i:i + len(old)]
            s, e = min(c["start"] for c in span), max(c["end"] for c in span)
            step = (e - s) / len(new)
            new_chars = [{"char": ch, "start": s + k * step, "end": s + (k + 1) * step}
                         for k, ch in enumerate(new)]
            text = text[:i] + new + text[i + len(old):]
            chars = chars[:i] + new_chars + chars[i + len(old):]
            pos = i + len(new)
    return text, chars


def fmt(frame, fps):
    ms = int(round(frame * 1000 / fps))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wx_json")
    ap.add_argument("out_srt")
    ap.add_argument("report")
    ap.add_argument("--fps", type=float, default=60)
    ap.add_argument("--end-frame", type=int)
    ap.add_argument("--max-chars", type=int, default=14)
    ap.add_argument("--merge-chars", type=int,
                    help="soft limit when merging a too-short cue into a neighbour (default: --max-chars)")
    ap.add_argument("--max-sec", type=float, default=1.8)
    ap.add_argument("--min-sec", type=float, default=0.5)
    ap.add_argument("--pause", type=float, default=0.25)
    ap.add_argument("--max-char-sec", type=float, default=0.35)
    ap.add_argument("--fix", action="append", default=[])
    ap.add_argument("--term", action="append", default=[])
    ap.add_argument("--engine", default="deepcut")
    a = ap.parse_args()
    if a.merge_chars is None:
        a.merge_chars = a.max_chars

    fixes = [tuple(f.split("=", 1)) for f in a.fix]
    lexicon = Trie(a.term + [new for _, new in fixes])
    data = json.loads(Path(a.wx_json).read_text(encoding="utf-8"))
    tokens, fixed = [], []
    for sid, seg in enumerate(data["segments"]):
        chars = [c for c in seg.get("chars", [])]
        if not chars or "".join(c["char"] for c in chars) != seg["text"]:
            raise SystemExit(f"segment {sid}: no usable char alignment (run WhisperX with "
                             "--align_model + --return_char_alignments)")
        for c in chars:  # unaligned chars (spaces, digits) inherit neighbours below
            c.setdefault("start", None)
            c.setdefault("end", None)
        last = seg["start"]
        for c in chars:
            if c["start"] is None:
                c["start"] = c["end"] = last
            c["end"] = min(c["end"], c["start"] + a.max_char_sec)
            last = c["end"]
        text, chars = apply_fixes(seg["text"], chars, fixes)
        fixed += [{"segment": sid, "from": o, "to": n} for o, n in fixes if o in seg["text"]]
        pos = 0
        for tok in word_tokenize(text, custom_dict=lexicon, engine=a.engine, keep_whitespace=True):
            span = chars[pos:pos + len(tok)]
            pos += len(tok)
            if tok.strip():
                tokens.append({"text": tok, "seg": sid,
                               "s": min(c["start"] for c in span), "e": max(c["end"] for c in span)})
        if pos != len(chars):
            raise SystemExit(f"segment {sid}: tokenizer/char length mismatch")

    cues, cur = [], []
    for t in tokens:
        if cur and (t["seg"] != cur[-1]["seg"] or t["s"] - cur[-1]["e"] >= a.pause
                    or t["e"] - cur[0]["s"] > a.max_sec
                    or count(join(cur + [t])) > a.max_chars):
            cues.append(cur)
            cur = []
        cur.append(t)
    if cur:
        cues.append(cur)

    gap, rows = 2, []
    for c in cues:
        text = join(c)
        if not text:
            continue
        s = round(c[0]["s"] * a.fps)
        e = round(c[-1]["e"] * a.fps)
        e = min(max(e, s + round(a.min_sec * a.fps)), s + round(a.max_sec * a.fps))
        rows.append([s, e, text])
    for i in range(len(rows) - 1):
        rows[i][1] = min(rows[i][1], rows[i + 1][0] - gap)
    # Fast speech: a cue squeezed under --min-sec by the next one flickers. Merge it
    # with its shorter neighbour when the result stays within --merge-chars / --max-sec.
    min_f, max_f = round(a.min_sec * a.fps), round(a.max_sec * a.fps)
    changed = True
    while changed:
        changed = False
        for i, (s, e, t) in enumerate(rows):
            if e - s >= min_f:
                continue
            opts = []
            if i + 1 < len(rows):
                opts.append((i, i + 1))
            if i > 0:
                opts.append((i - 1, i))
            for j, k in sorted(opts, key=lambda p: count(rows[p[0]][2] + rows[p[1]][2])):
                text = join([{"text": rows[j][2]}, {"text": rows[k][2]}])
                if count(text) <= a.merge_chars and rows[k][1] - rows[j][0] <= max_f:
                    rows[j:k + 1] = [[rows[j][0], rows[k][1], text]]
                    changed = True
                    break
            if changed:
                break
    if a.end_frame:
        rows = [r for r in rows if r[0] < a.end_frame]
        if rows:
            rows[-1][1] = min(rows[-1][1], a.end_frame)
    rows = [r for r in rows if r[1] > r[0]]

    lines = []
    for n, (s, e, t) in enumerate(rows, 1):
        lines += [str(n), f"{fmt(s, a.fps)} --> {fmt(e, a.fps)}", t, ""]
    Path(a.out_srt).write_text("\r\n".join(lines), encoding="utf-8-sig", newline="")
    durs = [(e - s) / a.fps for s, e, _ in rows]
    report = {"cues": len(rows), "tokens": len(tokens), "fixes": fixed,
              "max_chars": max((count(t) for *_, t in rows), default=0),
              "shortest_s": round(min(durs, default=0), 3), "longest_s": round(max(durs, default=0), 3),
              "under_min": [t for (s, e, t) in rows if (e - s) / a.fps < a.min_sec - 1e-6],
              "over_chars": [t for *_, t in rows if count(t) > a.max_chars],
              "timing": "WhisperX character alignment (machine); verify against audio"}
    Path(a.report).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(rows)} cues, max {report['max_chars']} chars, "
          f"{report['shortest_s']}-{report['longest_s']} s, {len(report['under_min'])} squeezed by next cue")


if __name__ == "__main__":
    main()
