# FilmCraft Video Render

สกิลสำหรับ export sequence ที่ตัดต่อเสร็จแล้วเป็น H.264 MP4 โดยแยกเลือก sequence แนวนอนและแนวตั้งอย่างถูกต้อง ฝังซับได้ พร้อม SRT sidecar และ normalize เสียงประมาณ −14 LUFS

- รายละเอียดขั้นตอนอยู่ที่ [[skills/filmcraft-render-video]]
- เก็บไฟล์ `.fcproj` ไว้ในโฟลเดอร์ฟุตเทจที่ผู้ใช้ระบุ; ถ้าโปรเจกต์เดียวกันอยู่ใน Shared ให้คัดลอกเข้าโฟลเดอร์นั้นก่อน แล้ว render จากไฟล์ในโฟลเดอร์งาน
- ตรวจ active sequence และใช้สำเนา `.fcproj` ชั่วคราวแยกต่อ sequence เพื่อไม่บันทึกทับโปรเจกต์ที่เปิดอยู่ใน FilmCraft
- ตรวจไฟล์ด้วย `ffprobe`, `ebur128`, `blackdetect` และภาพตัวอย่างก่อนส่ง
- ถ้ามีไฟล์ render ที่ตรวจผ่านแล้ว ให้คัดลอกโดยไม่ re-encode และเทียบ SHA-256 แทนการ render ซ้ำ
