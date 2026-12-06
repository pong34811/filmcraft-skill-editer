# FilmCraft Video Render

สกิลสำหรับ export sequence ที่ตัดต่อเสร็จแล้วเป็น H.264 MP4 โดยแยกเลือก sequence แนวนอนและแนวตั้งอย่างถูกต้อง ฝังซับได้ พร้อม SRT sidecar และ normalize เสียงประมาณ −14 LUFS

- ขั้นตอนหลักอยู่ที่ [[skills/filmcraft-render-video]]
- ก่อน render ให้ตรวจ project และลำดับที่ active; ใช้สำเนา `.fcproj` แยกต่อ sequence เพื่อไม่บันทึกทับโปรเจกต์ต้นฉบับหรือหน้าต่าง FilmCraft ที่เปิดอยู่
- ตรวจ output ด้วย `ffprobe`, `ebur128`, `blackdetect` และภาพตัวอย่างก่อนส่ง
- หากมีไฟล์ render ที่ผ่าน QC แล้ว ให้คัดลอกแบบไม่ re-encode และเทียบ SHA-256 แทนการ render ซ้ำ
