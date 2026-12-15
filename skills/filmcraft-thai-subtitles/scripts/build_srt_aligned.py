"""Build final Thai SRTs from reconciled chunk text + per-chunk forced alignment.

chunk (VAD span on the edited audio, signal-based) -> text from recon/<id>.json
 -> split at phrase spaces / pythainlp word boundaries into pieces <= 14 code points (house rule)
 -> each piece timed by Thai wav2vec2 CTC forced alignment INSIDE its chunk (no proportional split)
 -> SRT on the edit timeline: start = first phoneme - lead, end = last phoneme + hold, bridged across
    gaps < 0.4 s, min 0.5 s where room allows, never overlapping.
usage: py -3.13 build_srt.py [id ...]     -> srt/<id>.srt + srt/<id>.align.json + build_report.json
"""
import json, os, glob, re, sys
import numpy as np, soundfile as sf, torch, torchaudio
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
from pythainlp.tokenize import word_tokenize

D = os.environ.get("SUBFIX_DIR") or os.getcwd()   # work dir: wav/ tx/ recon/ srt/ qc/
SR, FPS = 16000, 60
MAXC, LEAD, HOLD, MIN_S, BRIDGE = 14, 0.03, 0.25, 0.5, 0.4
MODEL = "airesearch/wav2vec2-large-xlsr-53-th"
THAI = re.compile(r"[\u0e00-\u0e7f]")
LEADMARK = re.compile(r"^[\u0e46\u0e2f\u0e30-\u0e3a\u0e47-\u0e4e]")
os.makedirs(os.path.join(D, "srt"), exist_ok=True)

dev = "cuda" if torch.cuda.is_available() else "cpu"
proc = Wav2Vec2Processor.from_pretrained(MODEL)
model = Wav2Vec2ForCTC.from_pretrained(MODEL).to(dev).eval()
vocab = proc.tokenizer.get_vocab()
BLANK = vocab["[PAD]"]


def clean(t):
    t = re.sub(r"[^\u0e00-\u0e7fA-Za-z0-9 %.,!?'+\-]", "", t)          # drop foreign-script junk
    t = re.sub(r"(?<=[\u0e00-\u0e7f])\s+(?=[\u0e00-\u0e7f])", " ", t)
    t = re.sub(r"\.{2,}|…", " ", t)
    t = re.sub(r"(^|\s)-+|-+(\s|$)", " ", t)                           # speaker dashes
    t = re.sub(r"(?<=[\u0e00-\u0e7f])-+(?=[\u0e00-\u0e7f])", " ", t)
    t = re.sub(r"\s+ๆ", "ๆ", t)
    return re.sub(r"\s+", " ", t).strip(" -,.")


def pieces(text):
    """phrase (space) chunks, then words packed greedily into <= MAXC code points; no leading marks."""
    out = []
    for ph in text.split(" "):
        if not ph:
            continue
        if len(ph) <= MAXC:
            out.append(ph); continue
        words = [w for w in word_tokenize(ph, engine="newmm") if w.strip()]
        cur = ""
        for w in words:
            if cur and len(cur) + len(w) > MAXC:
                out.append(cur); cur = w
            else:
                cur += w
        if cur:
            out.append(cur)
    # merge tiny tail pieces (e.g. 'ครับ') into the previous one when it fits; keep ๆ attached
    res = []
    for p in out:
        if res and (LEADMARK.match(p) or (len(res[-1]) + len(p) <= MAXC and (len(p) <= 3 or len(res[-1]) <= 3))):
            res[-1] = res[-1] + ("" if THAI.match(p[:1] or "x") and THAI.search(res[-1][-1:]) else " ") + p
        else:
            res.append(p)
    # hard split anything still too long (single huge token)
    final = []
    for p in res:
        while len(p) > MAXC + 4:
            k = MAXC
            while k > 4 and LEADMARK.match(p[k:k + 1]):
                k -= 1
            final.append(p[:k]); p = p[k:]
        final.append(p)
    return final


def spoken(p):
    s = "".join(ch for ch in p if ch in vocab and THAI.match(ch))
    return s.replace("ๆ", "")


def align(seg, parts):
    """return [(s,e,conf)] per part relative to seg start; None entries for parts without Thai letters."""
    sp = [spoken(p) for p in parts]
    toks, owner = [], []
    for wi, s in enumerate(sp):
        if not s:
            continue
        if toks:
            toks.append(vocab["|"]); owner.append(-1)
        for ch in s:
            toks.append(vocab[ch]); owner.append(wi)
    if not toks:
        return [None] * len(parts)
    with torch.inference_mode():
        x = proc(seg, sampling_rate=SR, return_tensors="pt").input_values.to(dev)
        logp = torch.log_softmax(model(x).logits.float(), -1)
    T = logp.shape[1]
    if T < len(toks):   # chunk too short for the text: fall back to even spread (flagged)
        return [None] * len(parts)
    spf = (len(seg) / SR) / T
    ali, sc = torchaudio.functional.forced_align(logp, torch.tensor([toks], device=dev), blank=BLANK)
    ali, sc = ali[0].cpu().numpy(), sc[0].exp().cpu().numpy()
    tf = [[] for _ in toks]
    ti, prev = -1, BLANK
    for f, t in enumerate(ali):
        if t != BLANK and (t != prev or prev == BLANK):
            ti += 1
        if t != BLANK:
            tf[ti].append(f)
        prev = t
    res = []
    for wi in range(len(parts)):
        fr = [f for k, o in enumerate(owner) if o == wi for f in tf[k]]
        res.append((fr[0] * spf, (fr[-1] + 1) * spf, float(np.mean([sc[f] for f in fr]))) if fr else None)
    return res


def fmt(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def snap(t):
    return round(t * FPS) / FPS


def build(cid):
    tx = json.load(open(os.path.join(D, "tx", cid + ".json"), encoding="utf-8"))
    rp = os.path.join(D, "recon", cid + ".json")
    recon = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else None
    x, _ = sf.read(os.path.join(D, "wav", cid + ".wav"), dtype="float32")
    total = len(x) / SR
    chunks = tx["chunks"]
    if recon is not None:
        assert len(recon) == len(chunks), (cid, len(recon), len(chunks))
    cues = []
    for i, ch in enumerate(chunks):
        r = recon[i] if recon is not None else {"text": ch["a"], "conf": "ok" if ch["sim"] >= 0.6 else "check"}
        text = clean(r.get("text", ""))
        if not text:
            continue
        parts = pieces(text)
        a0, a1 = ch["start"], ch["end"]
        seg = x[int(a0 * SR):int(a1 * SR)]
        al = align(seg, parts)
        # fill parts without alignment between their aligned neighbours
        n = len(parts)
        for k in range(n):
            if al[k] is None:
                lo = max([al[j][1] for j in range(k) if al[j]] or [0.0])
                hi = min([al[j][0] for j in range(k + 1, n) if al[j]] or [a1 - a0])
                cnt = sum(1 for j in range(n) if al[j] is None)
                al[k] = (lo, max(lo + 0.3, hi if cnt == 1 else lo + (hi - lo) / max(1, cnt)), 0.0)
        for p, (s, e, c) in zip(parts, al):
            cues.append({"s": a0 + s, "e": a0 + e, "text": p, "conf": round(c, 2), "chunk": i,
                         "flag": r.get("conf", "ok"), "note": r.get("note", "")})
    cues.sort(key=lambda c: c["s"])
    for k, c in enumerate(cues):
        nxt = cues[k + 1]["s"] - LEAD if k + 1 < len(cues) else total
        st = max(0.0, c["s"] - LEAD)
        en = c["e"] + HOLD
        if nxt - en < BRIDGE:
            en = nxt
        en = min(en, nxt)
        if en - st < MIN_S:                                 # give short cues room if the gap allows
            en = min(st + MIN_S, nxt)
        if en - st < MIN_S:
            prev_end = cues[k - 1]["end"] if k else 0.0
            st = max(prev_end, en - MIN_S)
        c["start"], c["end"] = snap(st), snap(min(en, total))
    for k in range(len(cues) - 1):
        cues[k]["end"] = min(cues[k]["end"], cues[k + 1]["start"])
    # short-cue pass: borrow up to 0.2 s from the next cue, else merge with it (<= MAXC+4 chars)
    k = 0
    while k < len(cues):
        c = cues[k]
        if c["end"] - c["start"] < MIN_S and k + 1 < len(cues):
            n = cues[k + 1]
            want = snap(c["start"] + MIN_S)
            if want - n["start"] <= 0.2 and n["end"] - want >= MIN_S:
                c["end"] = n["start"] = want
            elif len(c["text"]) + len(n["text"]) <= MAXC and n["start"] - c["end"] < 0.3:
                sep = "" if THAI.search(c["text"][-1:]) and THAI.match(n["text"][:1]) else " "
                n["text"] = c["text"] + sep + n["text"]; n["start"] = c["start"]
                n["conf"] = min(n["conf"], c["conf"])
                if c["flag"] == "check":
                    n["flag"] = "check"
                cues.pop(k); continue
        k += 1
    cues = [c for c in cues if c["end"] - c["start"] >= 0.1]
    with open(os.path.join(D, "srt", cid + ".srt"), "w", encoding="utf-8", newline="") as f:
        for k, c in enumerate(cues, 1):
            f.write(f"{k}\r\n{fmt(c['start'])} --> {fmt(c['end'])}\r\n{c['text']}\r\n\r\n")
    json.dump(cues, open(os.path.join(D, "srt", cid + ".align.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return {"id": cid, "cues": len(cues), "check": sum(c["flag"] == "check" for c in cues),
            "lowconf": sum(c["conf"] < 0.45 for c in cues), "short": sum(c["end"] - c["start"] < 0.5 for c in cues),
            "recon": recon is not None}


if __name__ == "__main__":
    ids = sys.argv[1:] or sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(D, "tx", "*.json")))
    rep = []
    for cid in ids:
        r = build(cid); rep.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
    if not sys.argv[1:]:
        json.dump(rep, open(os.path.join(D, "build_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
