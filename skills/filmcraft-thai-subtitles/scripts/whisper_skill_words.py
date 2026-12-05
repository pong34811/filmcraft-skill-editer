"""Run whisper-skill's exact transcribe() settings and keep its word timestamps.

whisper-skill (github.com/215meng/whisper-skill, transcribe.py) calls faster-whisper
large-v3 with beam_size=5, word_timestamps=True, vad_filter=True,
min_silence_duration_ms=500, but writes only segment-level SRT. This wrapper
reuses those settings and saves the words in the asr_words_th.py schema so the
same short-cue builder can be compared fairly.

Usage: python whisper_skill_words.py in16k.wav out.json --model <large-v3 dir> [--language th]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asr_words_th as aw  # noqa: E402  (load_audio, build_words, _register_cuda)

ap = argparse.ArgumentParser()
ap.add_argument("wav")
ap.add_argument("out")
ap.add_argument("--model", required=True)
ap.add_argument("--language", default="th")
a = ap.parse_args()
aw._register_cuda()
from faster_whisper import WhisperModel  # noqa: E402

model = WhisperModel(a.model, device="cuda", compute_type="float16")
it, info = model.transcribe(aw.load_audio(a.wav), language=a.language, beam_size=5,
                            word_timestamps=True, vad_filter=True,
                            vad_parameters=dict(min_silence_duration_ms=500))
segs = [{"id": i, "start": s.start, "end": s.end, "text": s.text, "avg_logprob": s.avg_logprob,
         "words": [{"word": w.word, "start": w.start, "end": w.end, "p": w.probability} for w in (s.words or [])]}
        for i, s in enumerate(it)]
json.dump({"model": a.model, "duration": info.duration, "segments": segs, "words": aw.build_words(segs)},
          open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(segs)} segments")
for s in segs:
    print("[%6.2f-%6.2f lp=%.2f] %s" % (s["start"], s["end"], s["avg_logprob"], s["text"]))
