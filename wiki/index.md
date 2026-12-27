# ดัชนี Skill — filmcraft-skill-editer

หน้านี้สรุป skill ทั้งหมดใน `skills/` เพื่อให้ agent เลือกใช้ได้ถูกต้อง แต่ละ skill มี `SKILL.md` อธิบายขั้นตอนและวิธีตรวจสอบผล

## รายการ skill

| # | Skill | โฟลเดอร์ | สถานะ | รายละเอียด |
|---|---|---|---|---|
| 1 | [[skills/filmcraft-project\|filmcraft-project]] | `skills/filmcraft-project/` | ✅ มี SKILL.md + หน้า wiki | สร้างโปรเจกต์ FilmCraft ใหม่ พร้อม import คลิปและสร้าง timeline |
| 2 | [[skills/filmcraft-square\|filmcraft-square]] | `skills/filmcraft-square/` | ✅ มี SKILL.md + หน้า wiki | สร้าง sequence แนวนอน `16:9` และแนวตั้ง `9:16`, Zoom Focus VTuber และกล่องสี่เหลี่ยม |
| 3 | [[skills/filmcraft-thai-subtitles\|filmcraft-thai-subtitles]] | `skills/filmcraft-thai-subtitles/` | ✅ มี SKILL.md + หน้า wiki | นำเข้าซับ SRT ภาษาไทย (ถอดเสียงด้วย Descript MCP เป็นหลัก) เข้า FilmCraft; งานชุดหลายคลิปถอดจากเสียงที่ตัดแล้วด้วย 2 โมเดล + forced alignment |
| 4 | [[skills/filmcraft-mcp-setup\|filmcraft-mcp-setup]] | `skills/filmcraft-mcp-setup/` | ✅ มี SKILL.md + หน้า wiki | ตั้งค่า FilmCraft MCP server, `FILMCRAFT_CONTROL_TOKEN`, control port และทดสอบการเชื่อมต่อ `--bridge` |
| 5 | [[skills/filmcraft-workflow-edit\|filmcraft-workflow-edit]] | `skills/filmcraft-workflow-edit/` | ✅ มี SKILL.md + หน้า wiki | ตัดคลิป 16:9 / 9:16 ให้น่าดู: ฮุค ซูมเข้า ทรานซิชัน เลย์เอาต์แนวตั้ง BGM ducking (สคริปต์ `fc_cutplan.py`) |
| 6 | [[skills/filmcraft-render-video\|filmcraft-render-video]] | `skills/filmcraft-render-video/` | ✅ มี SKILL.md + หน้า wiki | Export MP4 จาก sequence ที่มีอยู่ พร้อมฝังซับ ทำ SRT sidecar และตรวจเสียง/เฟรม |
| 7 | [[skills/katy404-series-workflow\|katy404-series-workflow]] | `skills/katy404-series-workflow/` | ✅ มี SKILL.md + หน้า wiki | ตัดคลิป Katy404 รายวันตามมาตรฐาน Day 46 / สไตล์ Day 47–48 (`build_fc_day.py`), ปิดงานด้วย `closeout_qc.py` และสรุปงานทั้งโปรเจกต์ภาษาไทย |
| 8 | [[skills/filmcraft-overlay-cards\|filmcraft-overlay-cards]] | `skills/filmcraft-overlay-cards/` | ✅ มี SKILL.md + หน้า wiki | วางการ์ดภาพประกอบสีกรมท่าขอบ cyan/violet กลางจอ (~29%, dissolve 8 เฟรม) ตรงคำพูดทั้ง 16:9 และ 9:16 |
| 9 | [[skills/filmcraft-project-export\|filmcraft-project-export]] | `skills/filmcraft-project-export/` | ✅ มี SKILL.md + หน้า wiki | งานชุดหลายคลิปในโปรเจกต์เดียว (16:9 + 9:16 ต่อคลิป): สร้าง ใส่ซับ ตั้งเวลาการ์ด export และปิดงานด้วย `batch_closeout_check.py` + สรุปภาษาไทย |
| 10 | [[skills/youtube-downloader\|youtube-downloader]] | `skills/youtube-downloader/` | ✅ มี SKILL.md + หน้า wiki | โหลดวิดีโอ/เพลย์ลิสต์ YouTube ด้วย `yt-dlp` พักไฟล์ที่ `D:` แล้วคัดลอกลง `G:` พร้อมตรวจ SHA-256 + ความยาว (`stage_copy_verify.py`) |
| 11 | [[skills/filmcraft-stream-highlights\|filmcraft-stream-highlights]] | `skills/filmcraft-stream-highlights/` | ✅ มี SKILL.md | ทำรายการฟุตเทจไลฟ์ยาว หาช่วงน่าสนใจ 30 วิ–3 นาที (เล่นเกม/สนุก/meme) แล้วสร้าง 1 sequence ต่อคลิปใน `.fcproj` เดียว (`fc_highlight_timelines.py`) · โปรไฟล์เกม/หัวข้อ (Goose Goose Duck, Backrooms, PEAK, R.E.P.O., FREE TALK) ใน `references/topics/` · เทียบวิธี StreamLadder ClipGPT (คะแนนไวรัล, แชต, "clip that") ใน `references/streamladder-clipgpt.md` |
| 12 | [[skills/ffmpeg-skill\|ffmpeg-skill]] | `skills/ffmpeg-skill/` | ✅ มี SKILL.md + หน้า wiki | (third-party, kajisho5) ชุดสคริปต์ FFmpeg 41 เครื่องมือ: probe, ตัด, ต่อ, ซับ, loudness, export และตรวจไฟล์ตามแพลตฟอร์ม (`check.py`) |
| 13 | [[skills/filmcraft-clip-covers\|filmcraft-clip-covers]] | `skills/filmcraft-clip-covers/` | ✅ มี SKILL.md + หน้า wiki | ทำปกคลิป 16:9 และ 9:16 จากเฟรมจริงของคลิปและภาพตัวละครอ้างอิง (`make_covers.py`, `frame_sheet.py`) พร้อมตรวจข้อมูลส่วนตัวและเครดิต |

> ถอดเสียงไทยเป็นซับ: ใช้ Descript MCP เท่านั้น

## วิธีเพิ่ม skill ใหม่

1. สร้างโฟลเดอร์ `skills/<ชื่อทักษะ-ascii-lowercase-hyphen>/`
2. เขียน `SKILL.md` ตามรูปแบบใน `AGENTS.md` (frontmatter name/description, When to use, Steps, Verify, Pitfalls)
3. เพิ่มแถวในตารางหน้านี้ (`wiki/index.md`)
4. (เสนอ) สร้างหน้าย่อยใน `wiki/skills/<ชื่อ>/` หากต้องการบันทึกรายละเอียดมากกว่านี้

## เชื่อมโยง

- [AGENTS.md](../AGENTS.md) — กฎการทำงานร่วมกันของทุก agent ใน repo นี้
- [[graph]] — กราฟความรู้ใน Obsidian
- โฟลเดอร์ทำงานร่วม: `C:\Users\pc-server\OpenBot\Shared\filmcraft\`
- FilmCraft CLI: `C:\Program Files\FilmCraft\filmcraft-cli.exe` (v0.21.0)
