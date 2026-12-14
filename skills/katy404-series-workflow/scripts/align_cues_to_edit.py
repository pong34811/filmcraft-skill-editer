"""Time Thai caption cues to the speech in an EDITED clip (forced alignment, no guessing).

Why: cue times split in proportion to text length drift 0.5-2 s from the voice (Day 53: 30/65 cues
off by > 0.25 s). Aligning the known cue text against the exported audio measures each cue's real
start/end on the final timeline, so cuts, re-cuts and removed pauses are already accounted for.

Model: airesearch/wav2vec2-large-xlsr-53-th (Thai CTC, chars + '|'), torchaudio.functional.forced_align.
Needs: torch (CUDA optional), torchaudio >= 2.1, transformers, soundfile, numpy, ffmpeg on PATH.

Usage:
  python align_cues_to_edit.py --media "<JOB>/exports/Katy404_Day53_9x16_final.mp4" \
      --cues "<JOB>/_work/day53_cues_spoken.json" --out "<JOB>/katy404_day53_th.srt" \
      [--old "<JOB>/katy404_day53_th.srt.bak"] [--fps 60] [--lead 0.03] [--hold 0.25]

cues JSON = ordered list covering EVERYTHING audible in the edit, in order:
  [["สวัสดีทุกทุกคน", "สวัสดีทุกๆคน"],   # [spoken form for alignment, displayed cue text]
   ["นะมองเลยว่า", null],                # speech you do not caption (still needed for alignment)
   ["เป็นวันที่ห้าสิบสาม", "เป็นวันที่ 53"], ...]
Spoken form: Thai letters only, no spaces; write numbers and English as spoken
("2,579" -> "สองพันห้าร้อยเจ็ดสิบเก้า", "Minecraft" -> "มายคราฟ", "ๆ" -> repeat the word).
Words that the edit cut out of the audio must NOT be in the list (re-transcribe the export to find them).

Output: SRT on the edit timeline (start = first phoneme - lead, frame-snapped; end = last phoneme + hold,
bridged to the next cue when the gap < 0.4 s; min 0.3 s; never overlapping), plus <out>.align.json.
Exit 0 ok, 1 bad input, 2 any displayed cue with mean CTC confidence < 0.45 (listen to those).
"""
import argparse, json, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf, torch, torchaudio
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

MODEL = "airesearch/wav2vec2-large-xlsr-53-th"


def load_audio(media):
    tmp = os.path.join(tempfile.mkdtemp(), "a16k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", media, "-map", "0:a:0", "-ac", "1", "-ar", "16000", tmp],
                   check=True)
    wav, sr = sf.read(tmp, dtype="float32")
    return wav


def parse_srt(path):
    def p(t):
        h, m, r = t.split(":"); s, ms = r.split(",")
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
    txt = open(path, encoding="utf-8-sig").read()
    return [(p(a), p(b), t) for a, b, t in re.findall(r"([\d:,]+) --> ([\d:,]+)\r?\n(.+?)\r?\n", txt)]


def ts(x):
    ms = round(x * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--media", required=True, help="exported MP4 (or wav) of the edited sequence")
    ap.add_argument("--cues", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--old", help="previous SRT, to print the per-cue start shift")
    ap.add_argument("--fps", type=float, default=60)
    ap.add_argument("--lead", type=float, default=0.03)
    ap.add_argument("--hold", type=float, default=0.25)
    a = ap.parse_args()

    spoken = json.load(open(a.cues, encoding="utf-8"))
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    proc = Wav2Vec2Processor.from_pretrained(MODEL)
    model = Wav2Vec2ForCTC.from_pretrained(MODEL).to(dev).eval()
    vocab = proc.tokenizer.get_vocab()
    blank = vocab["[PAD]"]

    tokens, owner = [], []
    for wi, (sp, _) in enumerate(spoken):
        if wi:
            tokens.append(vocab["|"]); owner.append(-1)
        for ch in sp:
            if ch not in vocab:
                sys.exit(f"char {ch!r} in spoken form {sp!r} is not in the model vocab (spell it in Thai)")
            tokens.append(vocab[ch]); owner.append(wi)

    wav = load_audio(a.media)
    total = len(wav) / 16000
    with torch.inference_mode():
        x = proc(wav, sampling_rate=16000, return_tensors="pt").input_values.to(dev)
        logp = torch.log_softmax(model(x).logits.float(), -1)
    spf = total / logp.shape[1]
    ali, scores = torchaudio.functional.forced_align(logp, torch.tensor([tokens], device=dev), blank=blank)
    ali, scores = ali[0].cpu().numpy(), scores[0].exp().cpu().numpy()

    tok_frames = [[] for _ in tokens]
    ti, prev = -1, blank
    for f, t in enumerate(ali):
        if t != blank and (t != prev or prev == blank):
            ti += 1
        if t != blank:
            tok_frames[ti].append(f)
        prev = t
    if ti != len(tokens) - 1:
        sys.exit("alignment did not consume all tokens")

    words = []
    for wi, (sp, disp) in enumerate(spoken):
        fr = [f for k, o in enumerate(owner) if o == wi for f in tok_frames[k]]
        words.append({"spoken": sp, "text": disp, "s": fr[0] * spf, "e": (fr[-1] + 1) * spf,
                      "conf": float(np.mean([scores[f] for f in fr]))})
    cues = [dict(w) for w in words if w["text"]]
    snap = lambda t: round(t * a.fps) / a.fps
    for k, c in enumerate(cues):
        nxt = cues[k + 1]["s"] - a.lead if k + 1 < len(cues) else total
        e = c["e"] + a.hold
        if nxt - e < 0.4:
            e = nxt
        c["start"] = snap(max(c["s"] - a.lead, 0))
        c["end"] = snap(min(e, nxt))
        if c["end"] - c["start"] < 0.3:
            c["end"] = snap(min(c["start"] + 0.3, total))
    for k in range(len(cues) - 1):
        cues[k]["end"] = min(cues[k]["end"], cues[k + 1]["start"])

    with open(a.out, "w", encoding="utf-8", newline="") as fh:
        for k, c in enumerate(cues, 1):
            fh.write(f"{k}\r\n{ts(c['start'])} --> {ts(c['end'])}\r\n{c['text']}\r\n\r\n")
    json.dump(words, open(a.out + ".align.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    old = parse_srt(a.old) if a.old else None
    low = 0
    for k, c in enumerate(cues):
        shift = ""
        if old and k < len(old) and old[k][2] == c["text"]:
            shift = f" shift {c['start'] - old[k][0]:+.2f}s"
        flag = "  <-- listen" if c["conf"] < 0.45 else ""
        low += bool(flag)
        print(f"{c['start']:7.2f}-{c['end']:7.2f} conf {c['conf']:.2f}{shift}  {c['text']}{flag}")
    print(f"cues {len(cues)}  audio {total:.2f}s  low-confidence {low}  -> {a.out}")
    sys.exit(2 if low else 0)


if __name__ == "__main__":
    main()
