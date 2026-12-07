# filmcraft-square

หน้านี้สรุปการใช้งาน skill **FilmCraft Square (16:9 & 9:16 VTuber Zoom)** สำหรับสร้างและปรับแต่ง sequence แนวนอน (`1920×1080`) และแนวตั้ง (`1080×1920`) ด้วย `filmcraft-cli.exe` (v0.21.0) ผ่าน live bridge (`--bridge 127.0.0.1:9876`) โดยไม่มีสัดส่วนอื่น

## หน้าที่หลัก

- แก้ไขสดในแอป FilmCraft ที่เปิดด้วย `--control 9876` ผ่าน `--bridge` แล้วจบด้วย `file.save` (ใช้ headless เฉพาะเมื่อปิดแอป หรือใช้กับ `inspect` / `render` / `export`)
- อ่าน project ids และขนาดฟุตเทจต้นฉบับด้วย `inspect project` และ `probe`
- สร้าง sequence เฉพาะ 2 สัดส่วนเท่านั้น: **แนวนอน `Main 16x9` (`1920×1080`)** และ **แนวตั้ง `Short 9x16` (`1080×1920`)**
- แนวนอน `16:9` + **Zoom Focus VTuber** เฉพาะช่วง hook / reaction / punchline
- **แนวตั้ง `9:16` มาตรฐาน 2 ชั้นเท่านั้น (ไม่ใส่พื้นหลัง blur):**
  - ชั้นบน (`y 0–1056`): เกม (`scale 97.7778`, `position [540, 528]`)
  - ชั้นล่าง (`y 1056–1920`, `1080×864`): VTuber เต็มความกว้างด้วย `rounded_crop` (ปรับอัตโนมัติผ่าน `scripts/vertical_two_pane.py` โดยไม่กระทบการ์ด `.png`/`.jpg`)
- รองรับการเพิ่ม shape กล่องสี่เหลี่ยมบนแทร็กวิดีโอด้านบน และ export ด้วย preset `"YouTube 1080p Full HD"` (`16:9`) หรือ `"YouTube Shorts 1080x1920"` (`9:16`)

## ไฟล์ที่เกี่ยวข้อง

- **Skill หลัก:** [SKILL.md](../../skills/filmcraft-square/SKILL.md)
- **สคริปต์แนวตั้ง 2 ชั้น:** [vertical_two_pane.py](../../skills/filmcraft-square/scripts/vertical_two_pane.py)

## เชื่อมโยง

- [[index]] — ดัชนี skill ทั้งหมด
- [[graph]] — กราฟความรู้ใน Obsidian
- [[README]] — คำอธิบายระบบ wiki
- [[skills/filmcraft-project]] — สร้าง `.fcproj` ก่อนเริ่มตัดต่อ
