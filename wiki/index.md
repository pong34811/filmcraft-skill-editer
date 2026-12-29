# ดัชนี Skill — filmcraft-skill-editer

หน้านี้สรุป skill ทั้งหมดใน `skills/` เพื่อให้ agent เลือกใช้ได้ถูกต้อง ลิงก์ในตารางเปิดหน้า wiki ของ skill นั้น ส่วนขั้นตอนและวิธีตรวจผลอยู่ใน `skills/<ชื่อ skill>/SKILL.md`

## Skill โปรเจกต์ (12 ตัว)

ทีมนี้เขียนและดูแลเอง

| Skill | เวอร์ชัน | ใช้ทำอะไร |
|---|---|---|
| [[skills/filmcraft-project\|filmcraft-project]] | 0.0.4 | สร้างโปรเจกต์ FilmCraft ใหม่ พร้อม import คลิปและสร้าง timeline |
| [[skills/youtube-downloader\|youtube-downloader]] | 0.0.5 | โหลดวิดีโอ/เพลย์ลิสต์ YouTube ด้วย `yt-dlp` พักไฟล์ที่ `D:` แล้วคัดลอกลง `G:` พร้อมตรวจ BLAKE3 (หรือ SHA-256 ถ้าไม่มี `blake3`) + ความยาว (`stage_copy_verify.py`) |
| [[skills/filmcraft-stream-highlights\|filmcraft-stream-highlights]] | 0.3.4 | ทำรายการฟุตเทจไลฟ์ยาว หาช่วงน่าสนใจ 30 วิ–3 นาที (เล่นเกม/สนุก/meme) แล้วสร้าง 1 sequence ต่อคลิปใน `.fcproj` เดียว (`fc_highlight_timelines.py`) · โปรไฟล์เกม/หัวข้อ (Goose Goose Duck, Backrooms, PEAK, R.E.P.O., FREE TALK) ใน `references/topics/` · เทียบวิธี StreamLadder ClipGPT (คะแนนไวรัล, แชต, "clip that") ใน `references/streamladder-clipgpt.md` |
| [[skills/filmcraft-square\|filmcraft-square]] | 0.3.4 | สร้าง sequence แนวนอน `16:9` และแนวตั้ง `9:16`, Zoom Focus VTuber และกล่องสี่เหลี่ยม |
| [[skills/filmcraft-workflow-edit\|filmcraft-workflow-edit]] | 0.2.3 | ตัดคลิป 16:9 / 9:16 ให้น่าดู: ฮุค ซูมเข้า ทรานซิชัน เลย์เอาต์แนวตั้ง BGM ducking (สคริปต์ `fc_cutplan.py`) |
| [[skills/filmcraft-thai-subtitles\|filmcraft-thai-subtitles]] | 0.2.4 | นำเข้าซับ SRT ภาษาไทยเข้า FilmCraft; ถอดเสียงด้วย Descript MCP ก่อน ถ้าใช้ไม่ได้ใช้ faster-whisper 2 โมเดลในเครื่อง (`transcribe_two_engine.py`) ซึ่งเก็บผลไว้ใช้ซ้ำ แล้วจับเวลาด้วย forced alignment |
| [[skills/filmcraft-overlay-cards\|filmcraft-overlay-cards]] | 0.0.3 | วางการ์ดภาพประกอบสีกรมท่าขอบ cyan/violet กลางจอ (~29%, dissolve 8 เฟรม) ตรงคำพูดทั้ง 16:9 และ 9:16 |
| [[skills/filmcraft-render-video\|filmcraft-render-video]] | 0.0.6 | Export MP4 จาก sequence ที่มีอยู่ พร้อมฝังซับ ทำ SRT sidecar และตรวจเสียง/เฟรม |
| [[skills/filmcraft-project-export\|filmcraft-project-export]] | 0.8.2 | งานชุดหลายคลิปในโปรเจกต์เดียว (16:9 + 9:16 ต่อคลิป): สร้าง ใส่ซับ ตั้งเวลาการ์ด export และปิดงานด้วย `batch_closeout_check.py` + สรุปภาษาไทย · `filmcraft_export_all.py` ข้ามตัวที่ไม่เปลี่ยนและทำพร้อมกันได้ด้วย `--jobs` |
| [[skills/filmcraft-clip-covers\|filmcraft-clip-covers]] | 0.1.1 | ทำปกคลิป 16:9 และ 9:16 จากเฟรมจริงของคลิปและภาพตัวละครอ้างอิง (`make_covers.py`, `frame_sheet.py`) พร้อมตรวจข้อมูลส่วนตัวและเครดิต · สไตล์ `classic` หรือ `label` |
| [[skills/katy404-series-workflow\|katy404-series-workflow]] | 0.3.4 | ตัดคลิป Katy404 รายวันตามมาตรฐาน Day 46 / สไตล์ Day 47–48 (`build_fc_day.py`), ปิดงานด้วย `closeout_qc.py` และสรุปงานทั้งโปรเจกต์ภาษาไทย |
| [[skills/filmcraft-mcp-setup\|filmcraft-mcp-setup]] | 0.0.3 | ตั้งค่า FilmCraft MCP server, `FILMCRAFT_CONTROL_TOKEN`, control port และทดสอบการเชื่อมต่อ `--bridge` |

## Skill third-party (ใน repo 10 รายการ และแนวคิดอ้างอิง 1 รายการ)

`ffmpeg-skill` คัดลอกมาจาก [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) (MIT) รุ่น 5.5.2 ซึ่งเป็นโปรแกรม Rust เรียกผ่าน `npx` (ไม่มีสคริปต์ Python ใน repo แล้ว) สิ่งที่แก้และวิธีอัปเดตอยู่ใน [VENDORED.md](../skills/ffmpeg-skill/VENDORED.md) ส่วน `llm-wiki` เป็นเอกสารแนวคิดที่ใช้กับ `wiki/` ไม่ใช่โฟลเดอร์ใน `skills/`

| Skill | เวอร์ชัน | ใช้ทำอะไร |
|---|---|---|
| [[skills/ffmpeg-skill\|ffmpeg-skill]] | 5.5.2 | คำสั่งเดียว `edit` และเครื่องมือย่อย 41 ตัว: ตัด, ต่อ, ซับ, loudness, export และตรวจไฟล์ตามแพลตฟอร์ม (`check --platform`) |
| [whisper, Descript, hyperframes](../third_party/VENDORED.md) | ดูในลิงก์ | ไฟล์ใน `third_party/`: เอกสารอ้างอิง Whisper, คู่มือ Descript และเครื่องมือทำกราฟิก |
| [superpowers, ponytail, astral, caveman](../.claude/settings.json) | ดูในลิงก์ | plugin / repo config; ล็อกรุ่นเดียวกันสำหรับ Claude Code, Codex, OpenCode และ Antigravity CLI (`superpowers`/`ponytail` ของ Antigravity ติดตั้งใน `~/.gemini/config/`); Hermes ตั้งค่าใน user config ดู [รายงาน](../docs/third-party-skills.md#hermes) |
| [context7, rea](../.mcp.json) | ดูในลิงก์ | MCP; ล็อกรุ่นเดียวกันทั้งสี่โปรแกรม; Hermes ใช้รุ่นเดียวกันผ่าน user config |
| [llm-wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) | — | แนวคิดฐานความรู้ถาวรของ Karpathy ที่ใช้อ้างอิงกับโฟลเดอร์ `wiki/` (ไม่ใช่ skill ใน `skills/`) |

> ถอดเสียงไทยเป็นซับ: ใช้ Descript MCP ก่อน ถ้าใช้ไม่ได้ให้เปลี่ยนไปใช้ `faster-whisper` 2 โมเดลในเครื่องทันที แล้วตรวจกับเสียงจริงทุกครั้ง

## วิธีเพิ่ม skill ใหม่

1. สร้างโฟลเดอร์ `skills/<ชื่อทักษะ-ascii-lowercase-hyphen>/`
2. เขียน `SKILL.md` ตามรูปแบบใน `AGENTS.md` (frontmatter name/description, When to use, Steps, Verify, Pitfalls)
3. เพิ่มแถวพร้อมเลขเวอร์ชันใน `README.md`, `skills/README.md`, `wiki/README.md` และหน้านี้ โดยแยกตารางโปรเจกต์กับ third-party
4. สร้างหน้า `wiki/skills/<ชื่อ>.md` เพราะลิงก์ในตารางชี้ไปที่หน้านั้น
5. รัน `uv run --no-sync python scripts/link_skills.py` เพื่อให้ agent เจอ skill ใหม่ แล้วรัน `uv run --no-sync python scripts/check_versions.py`

## เชื่อมโยง

- [AGENTS.md](../AGENTS.md) — กฎการทำงานร่วมกันของทุก agent ใน repo นี้
- [[graph]] — กราฟความรู้ใน Obsidian
- โฟลเดอร์ทำงานร่วม: `C:\Users\pc-server\OpenBot\Shared\filmcraft\`
- FilmCraft CLI: `C:\Program Files\FilmCraft\filmcraft-cli.exe` (v0.21.0)

## External third-party tools

All 10 third-party entries ship with this repo as files, plugins, or MCP servers for Claude Code, Codex, OpenCode, and Antigravity CLI (with `superpowers`/`ponytail` installed in `~/.gemini/config/` for Antigravity CLI), and are separate from the 12 project skills. Versions, hooks, risks, and FilmCraft compatibility are in [docs/third-party-skills.md](../docs/third-party-skills.md); setup on a new machine is in [README.md](../README.md).

Use Hyperframes only to prepare graphics for FilmCraft. Keep the Thai subtitle path in `filmcraft-thai-subtitles`: Descript first, faster-whisper fallback, then proofread, resegment, and lint.