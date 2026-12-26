# Review → final handoff (_review → _final)

Runbook for the last step of a FilmCraft day: an export has been made, is technically valid, and is waiting on human listening before it can be called final.

## What the names mean

- `_review` — exported and technically valid, not yet approved. Nothing has been promised to the viewer.
- `_final` — the user has listened to the captions and confirmed the content. This is the deliverable name.

A rename changes no pixel: subtitles, zoom and layout are already burned into the MP4, so the review file and the final file are the same picture under two names. A re-render is required only when the content changes (caption text or timing, cut, split, overlay, layout, audio gain).

## The gate

Rename only when ALL of these are true:

1. `closeout_qc.py` exits 0 on both review MP4s: h264/aac, 1920×1080 or 1080×1920, SAR 1:1, equal frame counts, −14±0.5 LUFS, true peak ≤ −1 dBTP, no black segments.
2. Both MP4s have the same frame count — one cut, not two edits that happened to finish at the same duration.
3. One SRT serves both aspects, and it is the one that was burned: the `.srt` beside each MP4 must be md5-identical to each other, and md5-identical to the SRT that was imported into the project.
4. Every open item is closed by ear or by frame, and the answer is recorded per item (segment, what was heard, who checked). The lead may not close a numeral by inference.
5. Nothing was edited in the project after the export. Any caption, split, overlay or layout change invalidates the review file — re-export both, re-run QC, then rename the new pair.
6. The user's own QC is signed off. Until then the deliverable stays `_review`.

## Procedure

1. **QC the pair (read-only).** Invoke through the `terminal` tool:
   `python "<skill_dir>/scripts/closeout_qc.py" "<JOB>/export/Katy404_Day<N>_16x9_review.mp4" "<JOB>/export/Katy404_Day<N>_9x16_review.mp4" --strip-dir "<scratch>/day<N>_review"`
   Expect exit 0 and `PASS`. Record the LUFS/true peak it prints, not the exporter's claim. Day 55 measured −14.1 LUFS / TP −1.3 on both, 3564 frames, 59.413 s, black 0.
2. **Check the SRT pair.** md5 both `.srt` (must be equal), count cues (`grep -c -- '-->'`), then md5 against the job folder's SRT. Record any difference with its byte count and cue count — a matching cue count does not mean matching text.
3. **Close open items one at a time.** For each: what was expected, what was heard or seen, who confirmed, and the exact time range. Leave an item open rather than guessing.
4. **Rename only when the gate is fully green.** In `export/` (SRTs in `subtitle/`): `mv Katy404_Day<N>_16x9_review.mp4 Katy404_Day<N>_16x9_final.mp4` (and the `_9x16` pair), then the same for the two `.srt`. Move the review pair to `_qc/review/` (move, not copy) so the approved proof survives and `export/` + `subtitle/` hold only the shipped pair.
5. **Verify the rename.** Re-run `closeout_qc.py` on the `_final` files and confirm each MD5 equals the MD5 captured before the rename. A rename must not change content; a moved MD5 means something else touched the file.
6. **If a gate fails, do not rename.** Fix the content, re-export both aspects with `file.exportMedia` (`burnCaptions:true`, `"hardwareEncoding":"auto","settings":{"gpuRendering":"auto","effects":{"loudness":{"enabled":true,"target_lufs":-14,"true_peak_dbtp":-2.5}}}`), re-run QC, then rename the new pair. Report the blocker instead of shipping `_final` with a caveat.

## Traps

- An SRT sitting next to an MP4 is not proof it is the baked one. Day 55: both export SRTs were md5 `7aec5d03…` with 67 cues, while the job folder's `katy404_day55_th_review.srt` was 4479 bytes with a different md5 and the same 67 cues — same count, different bytes. Compare text/timing on a frame before trusting either.
- Renaming after a content change ships the wrong caption under the right name: the MP4 keeps the old burned text while `_final` promises the fixed one.
- Deleting `_review` before the user's final QC destroys the before/after evidence. Move it to `_qc/review/` instead.
- A long export still running can leave a half-written `_review` that probes fine but has a short duration — check frame count and duration against the timeline before QC.
- Two aspects must come from the same project state; if one was exported before the other's last edit, the frame counts can still match while the content differs. Compare the MD5 of the earlier export only when the project was not touched between them.
- Renaming on a drive that syncs (Google Drive) can briefly expose both names; wait for the sync to settle before telling the user the folder is clean.
- An older `_preview` (no burned captions, often near −11 LUFS) left in `export/` is not a deliverable and will be mistaken for one; move it out or delete it before the folder is called final.

## Verification

`closeout_qc.py` on both `_final` files exits 0 and prints PASS; each MD5 equals the pre-rename MD5; `export/` holds two MP4 and `subtitle/` holds two SRT and no `_review` left behind. If any of those three fails, the handoff is not done.
