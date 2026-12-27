# LLM Wiki — filmcraft-skill-editer

ไฟล์ในโฟลเดอร์นี้คือฐานความรู้ถาวร (persistent knowledge base) ที่ช่วยให้ agent แต่ละตัวเข้าใจการทำงานของโปรเจกต์ FilmCraft และทักษะ (skill) ที่มีใน `skills/` ได้เร็วขึ้น แทนที่จะอ่านไฟล์ทั้งหมดซ้ำทุกครั้ง agent สามารถอ่านจาก wiki ที่สรุปและเชื่อมโยงข้อมูลไว้แล้ว

## โครงสร้าง

```
wiki/
  README.md       คำอธิบายระบบ wiki (ไฟล์นี้)
  index.md        ดัชนี skill ทั้งหมดและคำอธิบายสั้น ๆ
  skills/         หน้าละเอียดของแต่ละ skill (สร้างเมื่อมี skill ใหม่)
  project.md      ข้อมูลโปรเจกต์ Katy404-5-12-2026 (คลิป, timeline, preset)
```

## วิธีใช้งาน

- เมื่อต้องการรู้ว่า skill ตัวไหนทำอะไร ให้อ่าน `wiki/index.md` ก่อน
- เมื่อเพิ่ม skill ใหม่ใน `skills/` ให้สร้างหน้าย่อยใน `wiki/skills/` และอัปเดต `wiki/index.md`
- เมื่อมีการเปลี่ยนแปลงโปรเจกต์ (เช่น เพิ่ม timeline, เปลี่ยน preset) ให้อัปเดต `wiki/project.md`

## Skill ที่มีใน repo ปัจจุบัน

| Skill | ที่อยู่ | ทำอะไร |
|---|---|---|
| filmcraft-project | `skills/filmcraft-project/` | สร้างโปรเจกต์ FilmCraft ใหม่ |
| filmcraft-square | `skills/filmcraft-square/` | สร้าง sequence แนวนอน `16:9` และแนวตั้ง `9:16`, Zoom Focus VTuber และกล่องสี่เหลี่ยม |
| filmcraft-thai-subtitles | `skills/filmcraft-thai-subtitles/` | ซับไทยจาก Descript หรือ Whisper สำรอง (WhisperX venv) เข้า FilmCraft |
| filmcraft-mcp-setup | `skills/filmcraft-mcp-setup/` | ตั้งค่า FilmCraft MCP server, `FILMCRAFT_CONTROL_TOKEN` และ control port `--bridge` |
| filmcraft-clip-covers | `skills/filmcraft-clip-covers/` | ทำปกคลิป 16:9 และ 9:16 จากเฟรมจริงของคลิป |
