Apply the [always-on rules](../SKILL.md#always-on-rules) before these steps. Paths are relative to the skill directory.

## Audio-only re-export (level fix without re-rendering)

Use when a finished export needs an audio correction — overall loudness, a hot hook, a level jump at a section boundary — while picture, cuts, burned-in captions and subtitle timings are already correct.

1. Decide what must not change. If only audio level is wrong, never re-encode the video: `-c:v copy` keeps the exact picture and leaves burned-in captions and the sidecar SRT valid, because no frame moved. A video re-encode costs time, adds a generation, and can throw a burned-in subtitle track out of step with the new audio.
2. Measure the file and each section that has its own level (hook vs body, per clip) before choosing gains: `ffmpeg -hide_banner -nostats -i in.mp4 -map 0:a:0 -af loudnorm=I=-14:TP=-1.5:print_format=json -f null -`. For a quick segment, put `-t`/`-ss` before `-i`. A single overall number hides a section jump — that is the exact failure a level check alone misses.
3. Turn each change into a linear gain and write a piecewise `volume` expression with precomputed constants: `volume='<lin_main>+(<lin_hook>-<lin_main>)*lt(t,<cut>)':eval=frame`, where `<cut>` is the picture cut in seconds at the timeline frame rate. Precompute `10**(dB/20)` yourself; do not put `pow()` or division inside the expression (it can fail at graph build and waste a long render), and test the filter on a 2 s sample before the full file.
4. Cap true peak with `alimiter=limit=<linear of the TP target>:attack=5:release=50:level=false` before the AAC encode, then measure the encoded file. AAC overshoot adds roughly 0.5 dB of true peak, so if the delivered file must meet −1.5 dBTP, limit around −2.0 dB pre-encode. The only measurement that counts is the one after encoding.
5. Render to `_work/` with `-map 0:v:0 -map 0:a:0 -c:v copy -af "<filters>" -c:a aac -b:a 320k -ar 48000 -movflags +faststart out.mp4`.
6. Verify before swapping: `ffprobe` for codec, size, fps, `nb_frames`, duration, audio rate and channels; `loudnorm` on the final file for the overall and each section; and video-stream identity via `ffmpeg -map 0:v:0 -c copy -f md5 -` on both files. Equal md5 plus the same frame count proves the picture is untouched; any mismatch means stop and restore the backup.
7. Copy the original to `_backup/<action>/`, then `mv` the new file over the old name. Keep `export/` to the brief's deliverables; write SRTs to `subtitle/` with the same stems.
8. Report measured I/TP per section, the artifact checked (name, size, frames, md5), and what was not measured (for example no ear check).
