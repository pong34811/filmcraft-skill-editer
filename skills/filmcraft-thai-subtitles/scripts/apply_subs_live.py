"""Replace the TH Subs caption track in BOTH the 16:9 (-vdo) and 9:16 (-short) sequence of each clip
with subfix/srt/<id>.srt, through the live FilmCraft app (bridge). Reads every track back and checks
cue count, first/last text and the stored style. Does NOT save; run file.save separately after announcing.
usage: py -3.13 apply_subs.py [id ...]"""
import json, os, re, sys, tempfile

from filmcraft_control import ask
from import_srt_filmcraft import STYLE as LAYOUTS, style_diff

D = os.environ.get("SUBFIX_DIR") or os.getcwd()   # work dir: wav/ tx/ recon/ srt/ qc/
PORT = os.environ.get("FILMCRAFT_CONTROL_PORT", "9876")
CAPTION_NAME = "TH Subs"
BASE = dict(font="Mitr", fontStyle="Bold", color="#ffffff", outlineColor="#000000", background=False, align="center")
STYLE = {"vdo": {**BASE, **LAYOUTS["16x9"]}, "short": {**BASE, **LAYOUTS["9x16"]["1056x864"]}}


def run_lines(lines):
    fd, p = tempfile.mkstemp(suffix=".jsonl"); os.close(fd)
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(l, ensure_ascii=False) for l in lines) + "\n")
    try:
        out = ask(PORT, "run", p)
    finally:
        os.remove(p)
    if '"ok":false' in out:
        sys.exit(f"FAIL: {out[-3000:]}")
    return out


def cmd(i, **params):
    return {"id": i, "params": params}


def ex(i, params="{}"):
    return json.loads(ask(PORT, "exec", i, params))


def insp(what):
    return json.loads(ask(PORT, "inspect", what))


def walk(n, out):
    for ch in n.get("children", []):
        out.append(ch); walk(ch, out)
    return out


def srt_cues(p):
    t = open(p, encoding="utf-8-sig").read().replace("\r\n", "\n")
    return [b.split("\n", 2)[2].strip() for b in re.split(r"\n\s*\n", t.strip()) if b.count("\n") >= 2]


cands = {c["id"]: c for c in json.load(open(os.environ["CANDIDATES_JSON"], encoding="utf-8"))}   # id -> title_th, game
seqs = {n.get("name"): n.get("item") for n in walk(insp("project")["root"], []) if n.get("type") == "Sequence"}
ids = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(os.path.join(D, "srt")) if f.endswith(".srt"))
rep = []
for cid in ids:
    c = cands[cid]
    t = re.sub(r'[\\/:*?"<>|]', " ", c["title_th"]).strip()
    srt = os.path.join(D, "srt", cid + ".srt")
    want = srt_cues(srt)
    for kind in ("vdo", "short"):
        name = f"{t}-{c['game']}-{kind}"
        sid = seqs[name]
        run_lines([cmd("sequence.open", item=sid)])
        assert insp("sequence")["id"] == sid
        old = ex("captions.list").get("tracks", [])
        replace = [tr for tr in old if tr.get("name") == CAPTION_NAME]   # only our track; other caption tracks stay
        if replace:
            run_lines([cmd("captions.deleteTrack", track=tr["id"]) for tr in replace])
        run_lines([cmd("captions.import", path=srt, name=CAPTION_NAME, language="th")])
        tracks = ex("captions.list").get("tracks", [])
        mine = [tr for tr in tracks if tr.get("name") == CAPTION_NAME]
        assert len(mine) == 1, (name, [tr.get("name") for tr in tracks])
        run_lines([cmd("captions.setStyle", track=mine[0]["id"], **STYLE[kind])])
        tracks = ex("captions.list").get("tracks", [])
        mine = [tr for tr in tracks if tr.get("name") == CAPTION_NAME]
        caps = mine[0].get("captions", []) if len(mine) == 1 else []
        ok = (len(mine) == 1 and len(caps) == len(want) and bool(want)
              and caps[0]["text"].strip() == want[0] and caps[-1]["text"].strip() == want[-1])
        bad_style = style_diff(mine[0].get("style", {}), STYLE[kind]) if mine else {}
        ok = ok and not bad_style
        r = {"id": cid, "seq": name, "old_tracks": len(replace), "other_tracks": len(old) - len(replace),
             "caps": len(caps), "srt": len(want), "bad_style": bad_style, "ok": ok}
        rep.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
        if not ok:
            sys.exit(f"mismatch in {name}: cues {len(caps)}/{len(want)}, style not stored: {bad_style or 'none'}")
json.dump(rep, open(os.path.join(D, "apply_subs_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
