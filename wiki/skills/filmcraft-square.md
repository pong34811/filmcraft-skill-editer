# filmcraft-square

หน้านี้สรุปการใช้งาน skill **FilmCraft Square (16:9 & 9:16 VTuber Zoom)** สำหรับสร้าง sequence แนวนอน (`1920×1080`) และแนวตั้ง (`1080×1920`) แบบ headless ด้วย `filmcraft-cli.exe` (v0.21.0) โดยไม่มีสัดส่วนอื่น

## หน้าที่หลัก

- อ่าน project ids และขนาดฟุตเทจต้นฉบับด้วย `inspect project` และ `probe`
- สร้าง sequence เฉพาะ 2 สัดส่วนเท่านั้น: **แนวนอน `Main 16x9` (`1920×1080`)** และ **แนวตั้ง `Short 9x16` (`1080×1920`)**
- ทำ **Zoom Focus VTuber** บนแทร็กบนสุดเฉพาะช่วง hook / reaction / punchline สลับกับช่วงเกม (ตัวอย่าง `katy404_day46` สำหรับต้นฉบับ `2560×1440`):
  - แนวนอน `16:9`: `Gameplay` (`scale: 75.0`, `position: [960.0, 540.0]`) + `VTuber Zoom` (`scale: 120.0`, `position: [384.0, 216.0]`)
  - แนวตั้ง `9:16`: `Game Top` + `VTuber Bottom` + `VTuber Full` (`scale: 180.0`, `position: [-1017.0, 624.0]`)
- รองรับการเพิ่ม shape กล่องสี่เหลี่ยมบนแทร็กวิดีโอด้านบน และ export ด้วย preset `"YouTube 1080p Full HD"` (`16:9`) หรือ `"YouTube Shorts 1080x1920"` (`9:16`)

## ไฟล์ที่เกี่ยวข้อง

- **Skill หลัก:** [SKILL.md](../../skills/filmcraft-square/SKILL.md)

## เชื่อมโยง

- [[index]] — ดัชนี skill ทั้งหมด
- [[graph]] — กราฟความรู้ใน Obsidian
- [[README]] — คำอธิบายระบบ wiki
- [[skills/filmcraft-project]] — สร้าง `.fcproj` ก่อนเริ่มตัดต่อ
