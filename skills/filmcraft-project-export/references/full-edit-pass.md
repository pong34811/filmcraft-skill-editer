# Full edit pass on landscape VTuber/gaming timelines

Order matters: subtitles/images/SFX are timed to source time, so do not ripple-cut the footage after them. For pre-cut highlight clips (≤2 min) keep the footage whole and add punch-in zooms instead of jump cuts.

## 1. Thai speech-to-text
- Team rule is Descript MCP first. If Descript refuses (sign-in or insufficient minutes), use the Whisper fallback (WhisperX venv command) in `filmcraft-thai-subtitles` and disclose the source.
- Whisper can repeat or omit speech under game audio. Export the edited sequence audio, optionally isolate vocals, and transcribe using the Whisper fallback command in `filmcraft-thai-subtitles`.
- Listen and proofread names, numbers and suspected hallucinations against the original audio. Keep profanity as spoken; flag uncertainty.
- Split at speech boundaries into one-line cues of ≤14 code points, without overlaps; do not infer timings from text length. Lint with `caption_lint.py --max-chars 14` → must print 0 problems.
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
