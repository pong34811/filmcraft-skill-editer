# filmcraft-project-export

สกิลสำหรับงานชุดหลายคลิปใน FilmCraft: โปรเจกต์เดียว (`.fcproj`) มี Timeline แนวนอน 16:9 และแนวตั้ง 9:16 คู่กันทุกคลิป ตั้งแต่สร้าง นำเข้า ใส่ซับ วางการ์ด ไปจนถึง export และปิดงาน

## หน้าที่หลัก

- สร้าง/เพิ่ม/ลบ Timeline ในโปรเจกต์ชุดเดียว (ลบด้วย `project.delete` แล้วตรวจด้วย `fc_sequence_manifest.py`)
- แก้สดในแอปผ่าน `--bridge 127.0.0.1:9876` สำรองไฟล์ก่อนแก้ทุกครั้ง และให้มีคนเขียนโปรเจกต์ได้ทีละคน
- ตั้งเวลาการ์ดภาพประกอบให้ตรง SRT (กลางจอ กว้างราว 29% ของเฟรม, dissolve 8 เฟรม)
- ตัด SRT จาก Descript เป็นคิวบรรทัดเดียว ≤14 ตัวอักษร แล้ว import เข้า `TH Subs` ทั้งสองแบบ (56; `lineSpacing` 2.0; 0.1706 / bottom 0.4302 for 1056/864; 608/1312 top 0.2814/size 46/outline 8; 0.683 clamped to 0.45)
- export ทุก Timeline ด้วย `filmcraft_export_all.py` ซึ่งข้ามตัวที่ไม่เปลี่ยน และทำพร้อมกันได้ด้วย `--jobs` ([กฎการข้าม](../../skills/filmcraft-project-export/references/export-jobs.md))
- **ปิดงานชุด:** `batch_closeout_check.py` หา MP4 ที่เก่ากว่าการแก้ล่าสุด (STALE), export ที่ขาด, ไฟล์ขาดท้าย, สลับแนว หรือความยาวไม่ตรง sequence, SRT ว่าง, คิว < 0.5 วินาที, คิวที่ขึ้นต้นด้วย "ๆ" และคำที่ยังไม่ยืนยัน แล้วสรุปงานภาษาไทยด้วย `templates/batch-summary-th.md`

## ไฟล์ที่เกี่ยวข้อง

- **Skill หลัก:** [SKILL.md](../../skills/filmcraft-project-export/SKILL.md)
- **มาตรฐานปิดงานแบบหลายคลิป (สถานะเป้าหมาย + รายการตรวจสิ่งที่ยังเปิดอยู่):** [batch-closeout-standard.md](../../skills/filmcraft-project-export/references/batch-closeout-standard.md)
- **สคริปต์ปิดงาน:** [batch_closeout_check.py](../../skills/filmcraft-project-export/scripts/batch_closeout_check.py)

## เชื่อมโยง

- [[skills/filmcraft-square]] — เลย์เอาต์แนวตั้ง 2 ชั้น (Mode B)
- [[skills/filmcraft-overlay-cards]] — การ์ดภาพประกอบ
- [[skills/filmcraft-thai-subtitles]] — ซับไทยจาก Descript
- [[skills/filmcraft-render-video]] — export MP4
