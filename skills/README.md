# skills

หนึ่งโฟลเดอร์ต่อหนึ่ง skill: `skills/<ชื่อ skill>/SKILL.md` รูปแบบไฟล์อยู่ใน [`AGENTS.md`](../AGENTS.md) ส่วนคำอธิบายแบบละเอียดอยู่ใน [`wiki/index.md`](../wiki/index.md)

## Skill โปรเจกต์ (12 ตัว)

ทีมนี้เขียนและดูแลเอง

| Skill | เวอร์ชัน | ใช้ทำอะไร |
|---|---|---|
| [`filmcraft-project`](filmcraft-project/SKILL.md) | 0.0.4 | เริ่มงานใหม่: สร้าง `.fcproj` นำเข้าคลิป สร้าง Timeline |
| [`youtube-downloader`](youtube-downloader/SKILL.md) | 0.0.5 | โหลดคลิปหรือเพลย์ลิสต์ YouTube พร้อมคัดลอกและตรวจไฟล์ |
| [`filmcraft-stream-highlights`](filmcraft-stream-highlights/SKILL.md) | 0.3.4 | หาไฮไลต์จากไลฟ์ยาวแล้วสร้าง Timeline ต่อคลิป |
| [`filmcraft-square`](filmcraft-square/SKILL.md) | 0.3.4 | Timeline 16:9 / 9:16, ซูม VTuber, เลย์เอาต์แนวตั้ง 2 ชั้น |
| [`filmcraft-workflow-edit`](filmcraft-workflow-edit/SKILL.md) | 0.2.3 | ตัดคลิปให้น่าดู: ฮุค ซูม ทรานซิชัน BGM |
| [`filmcraft-thai-subtitles`](filmcraft-thai-subtitles/SKILL.md) | 0.2.4 | ถอดเสียง ตรวจ และใส่ซับไทย |
| [`filmcraft-overlay-cards`](filmcraft-overlay-cards/SKILL.md) | 0.0.3 | วางการ์ดภาพประกอบให้ตรงคำพูด |
| [`filmcraft-render-video`](filmcraft-render-video/SKILL.md) | 0.0.6 | export MP4 และตรวจไฟล์ก่อนส่งมอบ |
| [`filmcraft-project-export`](filmcraft-project-export/SKILL.md) | 0.8.2 | งานชุดหลายคลิปในโปรเจกต์เดียว ตั้งแต่สร้างจนปิดงาน |
| [`filmcraft-clip-covers`](filmcraft-clip-covers/SKILL.md) | 0.1.1 | ปกคลิป 16:9 และ 9:16 จากเฟรมจริงของคลิป |
| [`katy404-series-workflow`](katy404-series-workflow/SKILL.md) | 0.3.4 | ซีรีส์ Katy404 รายวัน ตั้งแต่ตัดจนปิดงาน |
| [`filmcraft-mcp-setup`](filmcraft-mcp-setup/SKILL.md) | 0.0.3 | ตั้งค่า FilmCraft MCP server และ control port |

## Skill third-party (ใน repo 10 รายการ และแนวคิดอ้างอิง 1 รายการ)

`ffmpeg-skill` คัดลอกมาจาก [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) (MIT) รุ่น 5.5.2 ซึ่งเป็นโปรแกรม Rust เรียกผ่าน `npx` (ไม่มีสคริปต์ Python ใน repo แล้ว) สิ่งที่แก้และวิธีอัปเดตอยู่ใน [VENDORED.md](ffmpeg-skill/VENDORED.md) ส่วน `llm-wiki` เป็นเอกสารแนวคิดที่ใช้กับ `wiki/` ไม่ใช่โฟลเดอร์ใน `skills/`

| Skill | เวอร์ชัน | ใช้ทำอะไร |
|---|---|---|
| [`ffmpeg-skill`](ffmpeg-skill/SKILL.md) | 5.5.2 | แก้และตรวจวิดีโอด้วย FFmpeg ในเครื่อง |
| [whisper, Descript, hyperframes](../third_party/VENDORED.md) | ดูในลิงก์ | ไฟล์ใน `third_party/`: เอกสารอ้างอิง Whisper, คู่มือ Descript และเครื่องมือทำกราฟิก |
| [superpowers, ponytail, astral, caveman](../.claude/settings.json) | ดูในลิงก์ | plugin; ล็อกรุ่นเดียวกันสำหรับ Claude Code, Codex และ OpenCode |
| [context7, rea](../.mcp.json) | ดูในลิงก์ | MCP; ล็อกรุ่นเดียวกันทั้งสามโปรแกรม |
| [llm-wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) | — | แนวคิดฐานความรู้ถาวรของ Karpathy ที่ใช้อ้างอิงกับโฟลเดอร์ `wiki/` (ไม่ใช่ skill ใน `skills/`) |
