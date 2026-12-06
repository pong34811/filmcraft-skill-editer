# filmcraft-workflow-edit

หน้านี้สรุปการใช้งาน skill **FilmCraft Workflow Edit** สำหรับตัดคลิปแนวนอน 16:9 (`1920×1080`) และแนวตั้ง 9:16 (`1080×1920`) ให้น่าดูขึ้น แบบ headless ด้วย `filmcraft-cli.exe` (v0.21.0)

## หน้าที่หลัก

- เขียนแผนตัดต่อเป็น JSON แล้วรัน `fc_cutplan.py` เพื่อสร้าง sequence ใหม่ วางช่วงคลิปต่อกันด้วย `sourceIn`/`duration` ภาพกับเสียงจึงตรงกัน
- จังหวะตัด: ฮุคใน 1–3 วินาทีแรก ช่วงละ 2–8 วินาที เปลี่ยนภาพทุก 3–5 วินาที ทรานซิชันเฉพาะตอนเปลี่ยนฉาก
- ซูมเข้า (punch-in) 1.1–1.2 เท่าไปที่หน้าอวตารหรือจุดสำคัญในเกม โดยไม่ให้เห็นขอบดำ
- ฮุคตัวหนังสือไทยฟอนต์ Mitr สีเหลือง มีขอบ เด้งขยายเข้ามา
- เลย์เอาต์แนวตั้ง 3 แบบ: `full`, `fill` (ครอปเต็มจอ), `stack` (พื้นหลังเบลอ + เกมด้านบน + อวตารกรอบมุมมนด้านล่าง)
- BGM ลดเสียงเองตอนมีคนพูด (ducking −12 dB) และส่งออกที่ −14 LUFS

## ไฟล์ที่เกี่ยวข้อง

- **Skill หลัก:** [SKILL.md](../../skills/filmcraft-workflow-edit/SKILL.md)
- **สคริปต์:** `scripts/fc_cutplan.py`, `scripts/fc_timeline.py`
- **แผนตัวอย่าง:** `scripts/plan-16x9.json`, `scripts/plan-9x16-stack.json`

## เชื่อมโยง

- [[index]] — ดัชนี skill ทั้งหมด
- [[graph]] — กราฟความรู้ใน Obsidian
- [[skills/filmcraft-project]] — สร้าง `.fcproj` ก่อนเริ่มตัดต่อ
- [[skills/filmcraft-thai-subtitles]] — ใส่ซับไทยหลังตัดเสร็จ
- [[skills/filmcraft-square]] — ทำ Zoom Focus VTuber และกล่องสี่เหลี่ยม (`16:9` / `9:16`)
