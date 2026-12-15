# Subtitle reconciliation brief (template — example glossary from Armigon 2026-11)

Goal: for every speech chunk of a clip, decide the best Thai subtitle text, using TWO independent ASR
transcripts of the SAME audio chunk:
- `a` = Thai fine-tuned Whisper (biodatlab whisper-th-large-v3) — usually better Thai words/spelling.
- `b` = OpenAI Whisper large-v3 — sometimes better on game terms / names, sometimes drops words.
- `sim` = character similarity between a and b (0..1). Low sim = disagreement = less certain.

Input:  `<SUBFIX_DIR>\tx\<id>.json`  → {"chunks":[{start,end,a,b,sim}, ...]}
Output: `<SUBFIX_DIR>\recon\<id>.json` → a JSON list with ONE entry per chunk, same order, same count:
  [{"i": 0, "text": "...", "conf": "ok" | "check", "note": ""}, ...]

## Rules
1. Never invent words that are in neither a nor b. You may pick words from either, merge them, or fix an
   obvious mishearing ONLY when the context/glossary makes the intended word clear (e.g. "ค่าตะโกน"/"ฆ่าตะโกน" in
   Goose Goose Duck = "ฆาตกร"; "อาเมกอน"/"อามิกร" = "อาร์มิกอน").
2. text = "" (drop the chunk) when both are junk/non-speech: hallucinations like "ขอบคุณที่รับชม", "ซับไทย",
   "subscribe", "โปรดติดตาม", pure repeated syllables from noise, or text clearly unrelated to the clip.
   Keep real interjections (อ้าว, เฮ้ย, ห๊ะ, อุ๊ย) if both engines hear something similar.
3. Remove ASR artifacts: leading "- " speaker dashes, "..." , foreign-script garbage (Chinese/Korean/Russian
   letters etc. inside Thai words), "�". Keep real English words / game terms (Victory, UV, Oni, skip...).
4. Do not keep long word repetitions caused by ASR looping (e.g. "ผม ผม ผม ผม" → "ผม ผม ผม" is fine; 8x → 3x max).
5. Write natural casual Thai as spoken (ครับ/อะ/เว้ย ok). Keep spaces only between phrases (they become cue
   break points); never put spaces inside a Thai word.
6. conf = "ok" when a and b broadly agree (sim ≥ ~0.6) or your choice is clearly right; otherwise "check"
   (needs a human listen). Put the alternative reading in note when conf = "check".
7. Output valid UTF-8 JSON only; entries count must equal chunk count; keep i = chunk index.

## Glossary (people / terms in these streams)
- Streamer: Armigon = อาร์มิกอน (also called อาร์ม / อาม). He is a golem/Viking-era character with horns.
- Friends: Hoshi = โฮชิ, Nova / Novakun = โนว่า (โนว่าคุง), Yuria = ยูเรีย, Jun = จุน, Lia = เลีย,
  Sompong = สมพง, Nami = นามิ (donor), Joe = โจ้.
- Goose Goose Duck: ห่าน, เป็ด, ฆาตกร, โหวต, สกิป (skip), ประชุม, แคนาเดียน (Canadian role), นกพิราบ.
- PEAK: ปีน, เทียน, ซอมบี้, เครื่องบิน, สตามินา, MVP.
- Cat Mail Co: กล่อง, เรือ, พัสดุ, โดเนท 20 บาท / 899 บาท, หมวก, เสื้อ.
- RLcraft (Minecraft mod): ครีปเปอร์, มินิบอส, อีเวนต์, บ้านไม้.
- R.E.P.O.: เป็ด (duck monster), เอเลียน, อัญมณี, รถบรรทุก/รถ, ถ่ายเลือด.
- Backrooms: ผี, บอล (ball pit), มีด, ฉลาม, มรดก.
- Phasmophobia: ผี, ยูวี (UV), โอนิ (Oni), สติ (sanity) 3%, รถ (truck), ถ่ายรูป.
- Aniimo: ปูยักษ์, Cannot catch giant unit, ฉลาม, ปลาทอง, แมงมุม, โปเกมอน.

## Clip topics
See `<SUBFIX_DIR>\clip_topics.txt` (id, game, title, what happens).
