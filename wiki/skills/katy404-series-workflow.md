# Katy404 Rice Series Day

สกิลสำหรับตัดคลิป Katy404 ซีรีส์ "ปลูกข้าวจนกว่าจะ 10K ผู้ติดตาม" รายวันใน FilmCraft ตามมาตรฐาน Day 46 จนถึงปิดงาน

- รายละเอียดขั้นตอนอยู่ที่ [[skills/katy404-series-workflow]]
- สร้างโปรเจกต์เดียวมี 2 sequence (`Main 16x9`, `Short 9x16`) จาก plan JSON ด้วย `build_fc_day.py`
- ปิดงาน: อ่านโปรเจกต์กลับด้วย `fc_day_inspect.py` และตรวจ MP4 ด้วย `closeout_qc.py` (เสียง −14 LUFS, เฟรมดำ, MD5, ภาพแถบซับทุกวินาที)
- QC รอบสุดท้ายต้องทำหลังการแก้ครั้งล่าสุด โดยคนที่ไม่ใช่คน export
- สรุปงานทั้งโปรเจกต์เป็นภาษาไทย 8 หัวข้อด้วย `templates/project-summary-th.md`
- ตัวอย่างจริง Day 46: `references/day46-closeout.md`
- ตัวอย่างจริง Day 48 (สไตล์ Day 47 แนวนอน + แนวตั้ง: ตัดช่วงเงียบ 61→48.85 วิ, ซูม 9 จังหวะ + pop/whoosh, BGM −21 dB, VTuber เต็มจอในแนวตั้ง, ปัญหาซับไม่ตรงเสียง): `references/day48-day47-style.md`
