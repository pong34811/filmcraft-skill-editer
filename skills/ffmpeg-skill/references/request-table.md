# Request examples

Run commands from the scripts directory. See [all variants](requests.md) for requests missing here.

| User says | Do |
|-----------|----|
| "cut from 1:20 to 2:05", "trim the first 10 s" | `cut.py input.mp4 --start 1:20 --end 2:05` |
| "keep only these parts", "remove the middle" | `cut.py in.mp4 --segments 0-1:00,1:30-2:00` (`--remove 1:00-1:30`) |
| "cut out the pauses", "jump cuts", "just the real pauses, not inside a sentence" | `silence.py in.mp4` (`--speech-aware`; nothing removed: run again with the `--threshold` its `hint` names) |
| "cut the ums and uhs" | `silence.py in.mp4 --filler --words words.json` |
| "cut where they say X", "right after 'sales'" | `scenes.py in.mp4 --find "X" --words words.json` gives each time's `start`/`end` and `words`; cut with `cut.py in.mp4 --words words.json --word-segments FIRST-LAST`. Where X is shown, not said: look with `look.py --tiles` |
| "a 60 s highlight from this hour" | `scenes.py long.mp4 --highlights 6 --target 60 --edl picks.txt` (then `cut.py --segments` with picks.txt's lines joined by commas) |
| "cut on the beat" | `cut.py in.mp4 --segments ... --snap beats --snap-source beats.json` (`scenes.py --beats`; a WAV/MP3 music bed too) |
| "smooth slow motion" | `fit.py in.mp4 --duration 20 --smooth interpolate` (a 10 s clip at half speed; `--duration` is the target length) |
| "make it vertical / 9:16 / square" | `fit.py in.mp4 --aspect 9:16 --width 1080 --fit crop` (1080x1920; `pad` keeps all of it with bars, `blur` with a blurred background; without `--width` the source's size is kept) |
| "iPhone HDR / Dolby Vision looks washed out" | `color.py clip.mov --to-sdr` (`--strip-dovi` keeps HDR) |
| "burn in captions from this SRT", "caption it with these lines", "keep the subtitles toggleable" | `caption.py in.mp4 --srt subs.srt` (`--text cues.txt`; `--mode mux` keeps them toggleable) |
| "captions are three lines on a Short" | `caption.py in.mp4 --srt subs.srt --max-lines 2` (keep the template's value; the size shrinks) |
| "transcribe it and caption it", "words popping" | `caption.py in.mp4 --transcribe --animate pop --karaoke` |
| "our logo top-right", "a watermark" | `overlay.py in.mp4 --image logo.png --position top-right --scale 200` |
| "picture-in-picture", "insert" (a picture on top) | `overlay.py in.mp4 --video cam.mp4 --position bottom-right --scale 480` |
| "remove the green screen" | `overlay.py bg.mp4 --video green.mp4 --chromakey 0x00ff00` |
| "a lower third", "hook card", "sticker", "meme text" | `graphics.py in.mp4 --template lower-third --name "..."` (or `hook`, `sticker`, `meme`) |
| "use our brand fonts/colours/logo" | `--brand brand.json` on caption/overlay/graphics |
| "sync the lav mic", "line up two cameras", "the audio drifts out of sync" | `sync.py camera.mp4 mic.wav --replace-audio` (`--fix-drift` for drift) |
| "clean up the audio", "remove the hiss" | `audio.py in.mp4 --voice` (or `--denoise`) |
| "music under the talking", "duck harder" | `audio.py in.mp4 --music bed.mp3 --duck --fade-out 3` (placed in seconds: `--music-start S`, `--effects FILE --effects-start S`) |
| "give me the sound as WAV" | `audio.py in.mp4 -o in.wav` |
| "fade in", "fade out to black" | `fit.py in.mp4 --fade-in 1 --fade-out 1` (picture and sound; sound alone: `audio.py --fade-in`) |
| "remove the sound", "mute it" | `audio.py in.mp4 --mute` (the picture is copied; no sound track) |
| "audiogram", "turn this podcast into a video" | `render.py --template audiogram ep.m4a --image cover.png` |
| "make this a Reel / TikTok / Short / YouTube", "post it everywhere" | `render.py --template reels in.mp4 --cues cues.txt` (`--template all` for every platform; platform-sized export; 9:16 alone specifies shape) |
| "export for YouTube / Reels / X", "make a GIF preview", "ProRes / DNxHR / alpha master", "key and fill" | `export.py in.mp4 --preset youtube` (`gif`, `prores`, `dnxhr-hq`, `prores4444`, `key-fill`) |
| "a Reel of the first 15 seconds" | `export.py in.mp4 --preset reels --fit crop --duration 15` |
| "the recording is corrupted" | `export.py in.mp4 --preset copy --repair` |
| "how much quality was lost" / "did anything else change?" | `check.py final.mp4 --compare master.mp4` / `check.py new.mp4 --compare old.mp4 --expect-changed 12-18` (or `none`) |
| "cut to the product shot", "B-roll over this bit", "cutaway", "cut-in", "reaction cut" | `broll.py talk.mp4 --insert product.mp4 --at 12 --end 16 --audio b\|mix` |
| "join them without re-encoding", "smash cut" (a plain cut, no transition) | `join.py a.mp4 b.mp4 --copy --transition none` |
| "J-cut" (next sound starts early), "L-cut" (last sound runs late) | `join.py a.mp4 b.mp4 --transition none --audio-lead 0.5` (`--audio-lag 0.5`; each costs 0.5 s of a clip) |
| "several changes to one edit", 3+ steps, "I changed one stage, don't redo the rest" | `render.py project.json` (`--init` writes one; `--cache DIR` reuses unchanged stages) |
| "open it in Premiere / Resolve / Final Cut" | `render.py project.json --export-timeline edit.xml` (Premiere/Resolve; `.fcpxml` for Final Cut) |
| "every file in the folder", "use all the cores" | `batch.py FOLDER --recipe batch.json --jobs auto` |
