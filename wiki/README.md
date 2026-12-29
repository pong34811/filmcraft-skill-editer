# LLM Wiki — filmcraft-skill-editer

ไฟล์ในโฟลเดอร์นี้คือฐานความรู้ถาวร (persistent knowledge base) ที่ช่วยให้ agent แต่ละตัวเข้าใจการทำงานของโปรเจกต์ FilmCraft และทักษะ (skill) ที่มีใน `skills/` ได้เร็วขึ้น แทนที่จะอ่านไฟล์ทั้งหมดซ้ำทุกครั้ง agent สามารถอ่านจาก wiki ที่สรุปและเชื่อมโยงข้อมูลไว้แล้ว

## โครงสร้าง

```
wiki/
  README.md       คำอธิบายระบบ wiki (ไฟล์นี้)
  index.md        ดัชนี skill ทั้งหมดและคำอธิบายสั้น ๆ
  graph.md        จุดเริ่มต้นของ Graph view ใน Obsidian
  team-roles.md   หน้าที่ของแต่ละ agent และลำดับงาน
  skills/         หน้าของแต่ละ skill (สร้างเมื่อมี skill ใหม่)
```

## วิธีใช้งาน

- เมื่อต้องการรู้ว่า skill ตัวไหนทำอะไร ให้อ่าน `wiki/index.md` ก่อน
- เมื่อเพิ่ม skill ใหม่หรือเลื่อนเลขเวอร์ชัน ให้ทำตาม[ขั้นตอนใน README หลัก](../README.md#เพิ่มหรือแก้-skill)

## Skill ที่มีใน repo ปัจจุบัน

คำอธิบายแบบละเอียดอยู่ใน [index.md](index.md)

### Skill โปรเจกต์ (12 ตัว)

ทีมนี้เขียนและดูแลเอง

| Skill | เวอร์ชัน | ใช้ทำอะไร |
|---|---|---|
| [`filmcraft-project`](../skills/filmcraft-project/SKILL.md) | 0.0.3 | เริ่มงานใหม่: สร้าง `.fcproj` นำเข้าคลิป สร้าง Timeline |
| [`youtube-downloader`](../skills/youtube-downloader/SKILL.md) | 0.0.4 | โหลดคลิปหรือเพลย์ลิสต์ YouTube พร้อมคัดลอกและตรวจไฟล์ |
| [`filmcraft-stream-highlights`](../skills/filmcraft-stream-highlights/SKILL.md) | 0.3.4 | หาไฮไลต์จากไลฟ์ยาวแล้วสร้าง Timeline ต่อคลิป |
| [`filmcraft-square`](../skills/filmcraft-square/SKILL.md) | 0.3.3 | Timeline 16:9 / 9:16, ซูม VTuber, เลย์เอาต์แนวตั้ง 2 ชั้น |
| [`filmcraft-workflow-edit`](../skills/filmcraft-workflow-edit/SKILL.md) | 0.2.2 | ตัดคลิปให้น่าดู: ฮุค ซูม ทรานซิชัน BGM |
| [`filmcraft-thai-subtitles`](../skills/filmcraft-thai-subtitles/SKILL.md) | 0.2.3 | ถอดเสียง ตรวจ และใส่ซับไทย |
| [`filmcraft-overlay-cards`](../skills/filmcraft-overlay-cards/SKILL.md) | 0.0.2 | วางการ์ดภาพประกอบให้ตรงคำพูด |
| [`filmcraft-render-video`](../skills/filmcraft-render-video/SKILL.md) | 0.0.6 | export MP4 และตรวจไฟล์ก่อนส่งมอบ |
| [`filmcraft-project-export`](../skills/filmcraft-project-export/SKILL.md) | 0.8.2 | งานชุดหลายคลิปในโปรเจกต์เดียว ตั้งแต่สร้างจนปิดงาน |
| [`filmcraft-clip-covers`](../skills/filmcraft-clip-covers/SKILL.md) | 0.1.1 | ปกคลิป 16:9 และ 9:16 จากเฟรมจริงของคลิป |
| [`katy404-series-workflow`](../skills/katy404-series-workflow/SKILL.md) | 0.3.3 | ซีรีส์ Katy404 รายวัน ตั้งแต่ตัดจนปิดงาน |
| [`filmcraft-mcp-setup`](../skills/filmcraft-mcp-setup/SKILL.md) | 0.0.2 | ตั้งค่า FilmCraft MCP server และ control port |

### Skill third-party (ใน repo 10 รายการ และแนวคิดอ้างอิง 1 รายการ)

`ffmpeg-skill` คัดลอกมาจาก [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) (MIT) รุ่น 5.5.2 ซึ่งเป็นโปรแกรม Rust เรียกผ่าน `npx` (ไม่มีสคริปต์ Python ใน repo แล้ว) สิ่งที่แก้และวิธีอัปเดตอยู่ใน [VENDORED.md](../skills/ffmpeg-skill/VENDORED.md) ส่วน `llm-wiki` เป็นเอกสารแนวคิดที่ใช้กับ `wiki/` ไม่ใช่โฟลเดอร์ใน `skills/`

| Skill | เวอร์ชัน | ใช้ทำอะไร |
|---|---|---|
| [`ffmpeg-skill`](../skills/ffmpeg-skill/SKILL.md) | 5.5.2 | แก้และตรวจวิดีโอด้วย FFmpeg ในเครื่อง |
| [whisper, Descript, hyperframes](../third_party/VENDORED.md) | ดูในลิงก์ | ไฟล์ใน `third_party/`: เอกสารอ้างอิง Whisper, คู่มือ Descript และเครื่องมือทำกราฟิก |
| [superpowers, ponytail, astral, caveman](../.claude/settings.json) | ดูในลิงก์ | plugin / repo config; ล็อกรุ่นเดียวกันสำหรับ Claude Code, Codex, OpenCode และ Antigravity CLI (`superpowers`/`ponytail` ของ Antigravity ติดตั้งใน `~/.gemini/config/`); Hermes ตั้งค่าใน user config ดู [รายงาน](../docs/third-party-skills.md#hermes) |
| [context7, rea](../.mcp.json) | ดูในลิงก์ | MCP; ล็อกรุ่นเดียวกันทั้งสี่โปรแกรม; Hermes ใช้รุ่นเดียวกันผ่าน user config |
| [llm-wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) | — | แนวคิดฐานความรู้ถาวรของ Karpathy ที่ใช้อ้างอิงกับโฟลเดอร์ `wiki/` (ไม่ใช่ skill ใน `skills/`) |

### External third-party tools

See [docs/third-party-skills.md](../docs/third-party-skills.md) for versions, scope, always-on context, breaking changes, and compatibility notes, and [README.md](../README.md) for setup on a new machine. Verify this dated snapshot before updating.