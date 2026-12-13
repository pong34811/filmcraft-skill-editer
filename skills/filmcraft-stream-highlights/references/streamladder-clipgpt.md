# StreamLadder ClipGPT: how it picks moments, and what we copy

Researched 2026-12-12 from StreamLadder's own pages (marketing copy, not a technical spec; the model
itself is not published):

- https://www.streamladder.com/clipgpt/ai-clipping
- https://www.streamladder.com/clipgpt/virality-score
- https://www.streamladder.com/blog/twitch-auto-clips-your-guide-to-automatically-capturing-stream-highlights
- https://www.streamladder.com/blog/how-to-automatically-create-clips-from-your-stream-without-extra-editing
- https://www.streamladder.com/blog/best-clipping-software-for-streamers

## What ClipGPT does (as stated by StreamLadder)

| Step | ClipGPT | Our funnel today |
|---|---|---|
| Input | Twitch/Kick VOD link; YouTube streams by **file upload** | Local VOD folder (`youtube-downloader` first) |
| Signals | Chat activity spikes, emote reactions, voice excitement/emotion, audio spikes (laughing, shouting), in-game events (kills, boss, clutch), transcript keywords | Audio RMS/peak jumps per 60 s window (`features` → `shortlist`), Whisper transcript + contact sheet for the reviewer |
| Moment types | Funny reactions, chat interactions, spooky/intense moments, chaotic reactions, epic fails/big wins; game-agnostic ("moments people watch", works on Just Chatting/IRL) | Categories `gameplay` / `fun` / `meme` + game profiles in `topics/` |
| Ranking | **Virality Score 0–100** per moment; factors: audio energy, visual action, reaction intensity, **how cleanly the moment stands on its own outside the stream** | No score; reviewer gives `reason` only |
| Reason | Short reason per clip (e.g. "High chat excitement") | `reason` field (Thai) |
| Manual triggers | Streamer says **"clip that" / "clip this"** live → that moment is clipped too; **Find moments**: describe a moment in words or search the transcript | None |
| Output | Up to ~10 key moments per stream (launch post), ranked; edited: vertical crop with facecam/VTuber detection, animated captions, hashtags/hook | 4–8 per VOD, user approval table, FilmCraft sequences; captions/layout in later passes |
| Speed | ~5 min analysis per 2 h stream | Hours (CPU/GPU features + Whisper on shortlist) |

## What we copy into `filmcraft-stream-highlights`

1. **Score every clip 0–100** in the reviewer JSON (`virality` int) as the sum of four 0–25 parts, and
   keep the parts so the user can see why:
   - `energy`: voice/audio energy (laugh, scream, shout) — from `features` RMS jump and the transcript.
   - `action`: visual action on the contact sheet (chase, death, jump scare, big win).
   - `reaction`: how strong the streamer's (and chat's) reaction is.
   - `standalone`: understandable with no stream context in the first 3 s; needs no earlier setup.
     A clip that needs setup scores ≤ 10 here, so either start earlier or drop it.
2. **Sort the approval table by `virality` (high first)** and tell the user to post the top ones first;
   clips under 40 go into a "สำรอง" list instead of being built.
3. **"Clip that" triggers.** Search each transcript for the streamer asking for a clip
   (`คลิปไว้`, `คลิปตรงนี้`, `ตัดตรงนี้`, `clip that`, `clip this`, `คลิปเลย`) and add every hit to the
   shortlist as a must-review span (60 s before → 30 s after), even if its audio score is low.
4. **Chat signal for YouTube lives.** ClipGPT's main non-audio signal is chat spikes. A YouTube live
   replay keeps its chat: download it with
   `yt-dlp --skip-download --write-subs --sub-langs live_chat -o "<work>/chat/%(id)s" <URL>`
   (writes `<id>.live_chat.json`, one JSON object per line with a video offset in ms). Count messages
   per 30 s and per-window emote/laugh tokens (`555`, `ฮ่า`, `lol`, `www`, `草`, `!!!`); a window above
   the VOD's 90th percentile is a shortlist candidate. Chat lags the moment by ~5–20 s: shift the
   window start back 20 s. Not every VOD has chat replay (members-only, chat off, uploads); then skip it.
5. **Find moments on request.** When the user names a moment the funnel missed ("ตอนที่โดนผีไล่"),
   search the transcripts for its words and the contact sheets for the scene before saying it isn't there.

## What we do not copy

- Fully automatic publishing: this team keeps the user approval step before building.
- Game-event detection (kills/wins) is game-specific; use the `topics/` profiles instead.
- ClipGPT's vertical auto-crop: our 9:16 layout is the channel-approved two-pane recipe
  (`filmcraft-square` Mode B), not face-tracking.
