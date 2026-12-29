# filmcraft-thai-subtitles

หน้านี้สรุปการใช้งาน skill **FilmCraft Thai Subtitles** สำหรับสร้างและนำเข้าซับไตเติลภาษาไทยเข้าสู่โปรเจกต์ `.fcproj`

## หน้าที่หลัก

- ถอดเสียงภาษาไทยเป็น SRT ด้วย Descript MCP ก่อน ถ้าใช้ Descript ไม่ได้ให้เปลี่ยนไปใช้ `faster-whisper` 2 โมเดลในเครื่องทันที แล้วฟังตรวจคำและเวลา
- ถอดเสียงเดิมซ้ำโดยไม่โหลดโมเดล ถ้าตัดเสียงใหม่ให้ระบุรหัสคลิปหรือใช้ `--force` ([รายละเอียด](../../skills/filmcraft-thai-subtitles/references/asr-cache.md))
- แบ่งบรรทัดซับให้สั้นแบบ 1 บรรทัดต่อ cue (≥ 0.5 วินาที, ≤ 14 ตัวอักษรไทย, ห้ามขึ้นบรรทัด/คิวใหม่ด้วย `ๆ`) แล้วตรวจด้วย `caption_lint.py`
- ตรวจทานคำเฉพาะและชื่อเกม/แชมเปียนที่ Descript มักถอดเพี้ยน (เช่น `Chain` → `Shen`) ด้วยการฟังเสียงจริงก่อน export แบบฝังซับ
- นำเข้า SRT เป็น caption track ใน FilmCraft และใช้ฟอนต์ Mitr Bold ขนาด 56 ทั้งสอง sequence; ตรวจค่ากลับและภาพตัวอย่างหลังจัดตำแหน่ง

## ไฟล์ที่เกี่ยวข้อง

- **Skill หลัก:** [SKILL.md](../../skills/filmcraft-thai-subtitles/SKILL.md)
- **เอกสารอ้างอิง:** [filmcraft-srt-import.md](../../skills/filmcraft-thai-subtitles/references/filmcraft-srt-import.md)
- **สคริปต์ควบคุมหน้าต่างแอป:** [filmcraft_control.py](../../skills/filmcraft-thai-subtitles/scripts/filmcraft_control.py)

## เชื่อมโยง

- [[index]] — ดัชนี skill ทั้งหมด
- [[graph]] — กราฟความรู้ใน Obsidian
- [[README]] — คำอธิบายระบบ wiki
- [[skills/filmcraft-mcp-setup]] — ตั้งค่า control server (`--control 9876`) สำหรับกรณีนำเข้าซับเข้าหน้าต่างแอปที่เปิดอยู่
