---
name: youtube-downloader
description: Use when downloading YouTube videos/playlists as footage.
version: 0.0.4
author: claude
metadata:
  hermes:
    tags: [YouTube, yt-dlp, Footage, Google Drive]
---

# YouTube Downloader (footage for FilmCraft)

Download a YouTube video or playlist (usually multi-hour VTuber VODs) with `yt-dlp`, stage it on a local data drive, then copy verified MP4s into the user's `G:/My Drive/FilmCraft/<Channel>/<YYYY-MM>` folder.

Skill dir: `C:\Users\pc-server\Desktop\filmcraft-skill-editer\skills\youtube-downloader` (below: `SK`).

## When to use

- "โหลดคลิปลง G:\My Drive\FilmCraft\Hoshi_1489\2026-11 ให้หน่อย" + a playlist or video URL.
- Any job that needs YouTube footage on disk before a FilmCraft edit.

## Steps

1. Pre-flight (one call):
   ```bash
   yt-dlp --version; ffprobe -version | head -1
   tasklist | grep -i yt-dlp          # another download running? reuse its staging, do not start a second one
   df -h /d                           # ~6 GB per 4 h VOD at 1080p60
   ls -la "<DEST>"                    # what is already there
   ```
2. List the playlist and keep the IDs + durations for the final check:
   ```bash
   yt-dlp --ignore-config --flat-playlist --print "%(id)s | %(title)s | %(duration)s" "<URL>"
   ```
3. Pick explicit formats on one video (`--list-formats`). Default: `299+140` (1080p60 H.264 MP4 + M4A). If several audio languages exist, choose the original track's ID, not a dub.
4. Download to local staging as a tracked background job with completion notification (a 5-VOD playlist takes ~50 min):
   ```bash
   ST="D:/_staging/<channel>_<YYYY-MM>"; mkdir -p "$ST"
   yt-dlp --ignore-config -f "299+140/bv*[height<=1080][ext=mp4][protocol=https]+140" \
     --merge-output-format mp4 -o "$ST/%(id)s_%(title).120s.%(ext)s" --windows-filenames \
     --no-overwrites --download-archive "$ST/.download-archive.txt" --ignore-errors \
     --newline --progress-delta 60 -N 4 "<URL>" > "$ST/dl.log" 2>&1
   ```
   Poll with `grep -c Merging "$ST/dl.log"; grep ERROR "$ST/dl.log"; tail -1 "$ST/dl.log"`. To resume, rerun the same command with the same `$ST` (archive skips finished videos).
5. Copy and verify in one step (computes BLAKE3 while copying to `.part`, falls back to SHA-256 if `blake3` is missing, preserves mtime, never overwrites a different file, then reads back the destination to verify):
   ```bash
   uv run --no-sync python "SK/scripts/stage_copy_verify.py" "$ST" "<DEST>" --ids <id1>,<id2>,... --manifest "$ST/../<job>_manifest.json"
   ```
6. Delete `$ST` only after step 5 prints `ALL OK`, no yt-dlp still writes there, and the user has not asked to keep it. Report in Thai: titles, durations, total size, check result.

## Verify

- `stage_copy_verify.py` exit 0 / `ALL OK`: one MP4 per ID, size + hash (`hash_algo` = `blake3`, or `sha256` fallback) read back from destination equal to staging, video + audio streams.
- Each ffprobe duration matches the playlist `%(duration)s` from step 2 (±2 s).
- Re-list `<DEST>` once more right before reporting; files on Drive have vanished before.

## Pitfalls

- **Do not download straight into `G:/My Drive`.** Fragment/merge writes fail on the sync mount, and FilmCraft exports written there disappeared minutes later. Stage on `D:` and copy finished files.
- **Keep staging until `ALL OK`.** Another agent deleted the staging folder mid-verification once, leaving one file checkable only by size + duration. The script now hashes, copies and verifies one file at a time, so files already marked `OK` stay verified, but the rest still need staging.
- **One downloader per job.** Two agents were given the same playlist in this channel; check `tasklist` and the destination first, and never let two yt-dlp processes share a staging folder (corrupt merges).
- Keep the video ID as an untrimmed filename prefix; titles contain `｜ ⧸` and brackets, so match files by `startswith(id)`, not by glob with `[...]`.
- Generic selectors can pick HLS/m3u8 streams that fragment badly; prefer explicit IDs. HTTP 416 on resume → rerun with `--no-continue`.
- Anonymous access only. Never use `--cookies-from-browser` or a `cookies.txt` without the user's explicit OK; ask if a video needs sign-in.
- A `t=` in the URL is a seek position, not a clip range: download the full video unless the user gives start/end times.
