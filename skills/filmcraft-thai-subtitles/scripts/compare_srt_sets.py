"""Old vs new SRT, measured against the edited audio with the team's energy-based checker (no ASR).
Also text agreement: how much of each SRT's text matches an independent ASR (engine B, large-v3) of the same audio.
-> qc/compare.json + printed table"""
import json, os, re, subprocess, sys, glob, difflib

D = os.environ.get("SUBFIX_DIR") or os.getcwd()   # work dir: wav/ tx/ recon/ srt/ qc/
OLD = os.environ["OLD_SRT_DIR"]
CHK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_srt_sync.py")
os.makedirs(os.path.join(D, "qc"), exist_ok=True)


def sync(srt, wav):
    rp = os.path.join(D, "qc", "_tmp.json")
    subprocess.run(["py", "-3.13", CHK, srt, wav, "--report", rp], capture_output=True)
    r = json.load(open(rp, encoding="utf-8"))
    return r


def srt_text(p):
    t = open(p, encoding="utf-8-sig").read()
    return "".join(re.findall(r"-->.*\n(.+)", t))


def norm(t):
    return re.sub(r"[^\u0e00-\u0e7fA-Za-z0-9]", "", t)


ids = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(os.path.join(D, "srt")) if f.endswith(".srt"))
rows = []
for cid in ids:
    wav = os.path.join(D, "wav", cid + ".wav")
    tx = json.load(open(os.path.join(D, "tx", cid + ".json"), encoding="utf-8"))
    ref = norm("".join(c["b"] for c in tx["chunks"]))
    row = {"id": cid}
    for tag, p in (("old", os.path.join(OLD, cid + ".srt")), ("new", os.path.join(D, "srt", cid + ".srt"))):
        r = sync(p, wav)
        cues = r if isinstance(r, list) else r.get("cues", [])
        dr = sorted(abs(c["drift"]) for c in cues if c.get("drift") is not None)
        row[tag] = {"cues": len(cues),
                    "drift_med": round(dr[len(dr) // 2], 2) if dr else None,
                    "drift_gt04": sum(d > 0.4 for d in dr),
                    "silence": sum("silence" in (c.get("flags") or []) for c in cues),
                    "text_vs_B": round(difflib.SequenceMatcher(None, norm(srt_text(p)), ref, autojunk=False).ratio(), 3)}
    rows.append(row)
    print(cid, json.dumps({k: v for k, v in row.items() if k != "id"}, ensure_ascii=False), flush=True)
json.dump(rows, open(os.path.join(D, "qc", "compare.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
