# Day 57: incident lessons and recovery

Source: `katy404_day57_summary.md`, sections 1–5. This worked incident record complements the general edit and close-out procedure. The source reports both `_review` exports ready and awaiting user listening approval—not delivered as `_final`.

## Successful output baseline

- One project, `katy404_day57_v2.fcproj`, with `Main 16x9` (1920×1080) and `Short 9x16` (1080×1920), both 60 fps and 2,586 frames / 43.1 s.
- Opening: “สวัสดีทุกๆคน”; ending: “บ๊ายบาย”; menu and “1 2 3” excluded.
- Thai captions: Mitr Bold 56, one line, ≤14 characters, 41 cues, burned into both exports.
- Reported audio: −14.1 LUFS, −1.8 dB peak; no black frames or offline media. Treat these as historical report facts, not fresh verification.
- Both aspect-ratio exports and SRTs were in the Day 57 `exports` folder; copies also existed in Shared.

## Incident → diagnosis → prevention

| Failure | Root cause / impact | Recovery and prevention |
|---|---|---|
| Wrong source footage | `2026-12-18 19-14-44.mp4` (34.55 s) was not Day 57; a first edit/export had already been made. | Archive old work as `wrongfootage`; create fresh v2 from `2026-12-18 18-56-38.mp4` (57.15 s). Confirm source identity before editing. A source change requires rebuilding and re-deriving cuts; never reuse old frame positions. |
| Wrong reported duration | Raw project ticks were read as seconds, yielding 2 h 26 min. | Check media duration with `ffprobe`; do not label raw ticks as seconds. |
| Count-in retained at opening | Silence-based cut began at 1.947 s, retaining “1 2 3” (1.9–5.4 s); greeting begins at 6.77 s. | Listen/transcribe the first ~10 s before locking. Remove count-in and start/zoom on “สวัสดี”; verify first audible words in the rendered result. |
| Overlapping edits | Hermes and opencode both changed the Main cut. | Assign one editor per sequence. Read the project back against the locked plan after each fix; do not assume concurrent edits are harmless. The eventual cut was 2,586 frames. |
| Subtitle-less first export | Main was exported before its subtitle track existed; user had to reiterate that every edit needs subtitles. | Make captions an export gate: verify one `TH Subs` per sequence and burned captions in both latest exports. |
| Work stalled in a dependency chain | Portrait editor lacked crop values; subtitle owner waited for portrait completion and did not deliver SRT; exporter then waited for subtitles. | Measure/store that day's 9:16 layout in the locked plan up front. Lead actively resolves stalled assignments and hands off exact file paths. Do not block transcription on portrait completion when both use the locked cut. |
| Descript unavailable; Whisper friction | Session lacked Descript tools, so the authorized Whisper fallback was used. faster-whisper failed from an audio-library version mismatch; reading WAV manually and passing it to the model worked. ASR misheard “ยอดผู้ติดตาม” as “ยอบตรีตาม”. | Follow the current Descript-first/authorized fallback policy. Proofread names and key terms against audio; raw ASR is not final copy. |
| Agent/session or channel failure | Claude/Hermes turns hung 2–3 times; channel disconnected during reporting, requiring resend. | Preserve outputs/evidence, retry reporting after reconnect, and verify delivery/readback. Avoid duplicate edits while recovering. |
| Slow export/status uncertainty | Two exports took about 10 minutes; user had to ask for status several times. | Start long exports early, communicate progress/ETA, and verify both outputs. Job launch alone does not mean export completion. |

## Diagnostic order for a similar day

1. Confirm exact source identity and probe duration before creating/reusing a project. For wrong footage, isolate/archive the old project, plan, and outputs; build a fresh project and plan from correct media.
2. Listen to the first ~10 seconds. Locate greeting, menu, and count-in explicitly; start at the greeting, not at the first detected sound or speech event.
3. Establish one project and two sequences. Measure per-day vertical crop/layout before assigning portrait work; record values in the locked plan.
4. Assign one owner per sequence and make explicit handoffs with project/plan/SRT paths. Resolve blockers rather than creating a wait chain.
5. Lock and read back the cut/plan before subtitles. Transcribe the locked edited audio, proofread ASR, and import exactly one Thai subtitle track per sequence.
6. Export both captioned sequences. Verify duration with ffprobe (not project ticks), subtitle visibility, audio, and current output files.
7. Keep names `_review` until user listening/content approval and QC gates pass. Rename to `_final` only under the established review→final procedure.

## Unresolved items in the source report

- Speech around 25–35 s remained uncertain (“เป็นกำลังใจ”, “มากจนเกินไป”, and a short omitted “หาก”); listen before final approval.
- From about 18 s, vertical captions overlap game hearts. They were reportedly readable, with no room to move them higher; record as a visual limitation, not a fix.
- Cover art was still outstanding.
- User listening approval was pending, so `_review` was the correct state.
- The summary gives no exact commands for WAV ingestion or export progress reporting; do not invent them. Use current tool/workflow documentation.

## Verification

For a similar job, compare the latest project and exports against the locked plan: correct source, both sequences/frame counts, greeting/no count-in, captions baked into both, duration from ffprobe, audio and black-frame checks, online media, and explicitly resolved listening/visual items. The Day 57 summary is historical evidence, not a substitute for rerunning those checks.
