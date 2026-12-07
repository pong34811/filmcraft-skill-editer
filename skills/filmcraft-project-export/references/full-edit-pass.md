# Full edit pass on landscape VTuber/gaming timelines

Order matters: subtitles/images/SFX are timed to source time, so do not ripple-cut the footage after them. For pre-cut highlight clips (≤2 min) keep the footage whole and add punch-in zooms instead of jump cuts.

## 1. Thai speech-to-text
- Team rule is Descript MCP first. If Descript refuses (sign-in, "Insufficient media minutes"), ask the user before switching; offer local faster-whisper large-v3 (GPU) as the recommended fallback.
- Whisper on the raw game mix hallucinates loops ("มา มา มา…") and drops speech under game audio. Working recipe:
  1. `ffmpeg -i clip.mov -vn -ac 1 -ar 44100 audio/NN.mp3`
  2. Vocal isolation: `python -m demucs --two-stems=vocals -n htdemucs -o sep audio/NN.mp3`, then 16 kHz mono wav.
  3. Split vocals into islands with `silencedetect=n=-35dB:d=0.35` (merge gaps <0.25 s, drop <0.25 s), transcribe each island separately: `language="th", word_timestamps=True, vad_filter=False, beam_size=5, temperature=0, condition_on_previous_text=False, no_repeat_ngram_size=3`, offset word times by the island start.
  4. Drop segments with `no_speech_prob>0.6` or `avg_logprob<-1.0` and known hallucination phrases ("ติดตามตอนต่อไป", "ขอบคุณที่รับชม").
- Proofread from context in a corrections map (segment index → fixed text or null to drop): champion/game names (Mordekaiser, Wukong, Anivia, Zed, T1, Worlds), drop gibberish. Keep profanity as spoken. Tell the user the subs are a draft not checked by listening.
- Cue building: pythainlp `word_tokenize` per space-separated phrase, greedy pack ≤14 Thai code points, never leave a space between two Thai characters (join instead), time each cue by mapping character position onto the word-timestamp timeline, cap 1.5 s, min 0.5 s, no overlap. Lint with `caption_lint.py --max-chars 14` → must print 0 problems.
- Import per sequence: `import_srt_filmcraft.py --project P --sequence <id> --srt NN_th.srt --format 16x9 --size 56 --margin 0.19`.

## 2. Illustration images
- Sources that return direct files without scraping: Riot Data Dragon (`ddragon.leagueoflegends.com/api/versions.json`, then `cdn/img/champion/splash/<Champ>_0.jpg`, `cdn/<ver>/img/item/<id>.png`, `img/passive/<Champ>_P.png`; Wukong is `MonkeyKing`), Minecraft Wiki and Wikimedia Commons via MediaWiki API `generator=search&gsrnamespace=6&prop=imageinfo&iiprop=url` (add `iiurlwidth=960` for big photos). Send a User-Agent.
- Render each image as a full-frame 1920×1080 transparent PNG card (rounded white border, dark panel, Thai label in Mitr Bold, drop shadow) centred around (560,330): upper-left, clear of the bottom-right VTuber and the bottom subtitles. Upscale pixel-art icons with NEAREST. Full-frame PNGs need no motion params in FilmCraft.
- For a timing re-pass, read the relevant SRT and read the actual V2 items from `sequence.inspect` on each named sequence; match by sequence name, not row order, and compare start/end frames to the first cue that names or describes the image. Use the cue start rounded to the sequence frame, keep the card through that phrase or a same-topic beat (usually 1.5–2.5 s), and trim before the next topic. Do not trust an old edit-plan JSON or one screenshot as current ground truth. Reposition existing cards in place when possible; after each live save, inspect V2 again and render at cue start, middle, and end, checking the subtitle and avatar remain unobstructed. Place new cards on V2 and apply 8-frame cross-dissolves at both edges; reuse imported image assets rather than importing the same file again.

## 3. SFX and BGM
- Pick SFX by filename from the user's library at punchlines/reactions (≈4–6 per minute). Many files have leading silence: detect onset with `silencedetect=n=-40dB:d=0.05` and pass `sourceIn:{seconds:onset}`; limit `duration`. Alternate A2/A3 when they overlap.
- BGM from the library's `bgm_catalog.json` by mood (cute/playful for comedy, lofi for talk), on A4 from 0, re-placed back-to-back when shorter than the clip, constant_power fade 60 frames in / 120 out.

## 4. Mix
- Measure integrated LUFS with `ffmpeg -af ebur128=peak=true` (SFX over the used span from onset). Set clip gain (`clip.audioGain mode:set`) to: footage −15 LUFS, BGM −33, SFX −24 → voice ≈18 dB over BGM, ≈9 dB over SFX. Quiet/short SFX that gate to −70 get a manual gain.
- Clip gain is applied after clip effects, so a clip limiter does not catch peaks the gain adds. Put the limiter on the bus: `mixer.addInsert {strip:"Mix",effect:"hard_limiter",postFader:true}` then `mixer.setInsert {strip:"Mix",slot:0,params:{max:-1.5}}`. Result: about −14 to −16 LUFS, true peak ≤ −0.4 dBFS.

## 5. Punch-in zoom
- `timeline.razor` on V1 at zoom start and end (ticks = 254016000000/s; A1 stays whole), then on the middle clip `motion.scale 150`, `position [480,270]` → bottom-right quadrant, no black edges. Skip clips whose avatar is not bottom-right.

## 6. QC
- Render one frame per sequence at an image moment and a zoom moment (`render --seconds t --scale 0.25`, after `sequence.open --save`), contact-sheet them, check cards, subs, zoom edges, no offline media.
- After export: ffprobe 1920×1080 60/1, duration = source, ebur128 I and true peak.
