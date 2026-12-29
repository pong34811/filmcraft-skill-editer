# filmcraft-clip-covers

ทำปกคลิปที่ export แล้ว คลิปละ 2 สัดส่วน (`1920×1080` และ `1080×1920`) ใช้ได้ทุกช่อง

## หน้าที่หลัก

- ตัวละครจากภาพอ้างอิง ข้อความจากเนื้อหาจริง พื้นหลังจากเฟรมจริงของคลิป
- ตรวจและตัดชื่อผู้ชมในแชต QR code และข้อมูลส่วนตัว (`privacy_checked` + `redact`)
- การ์ดภาพประกอบ (ถ้ามี) ไม่ถูกข้อความหรือตัวละครบัง จึงเห็นเครดิต
- มี 2 สไตล์: `classic` (ค่าเริ่มต้น) และ `label` ซึ่งใช้แถบข้อความเอียงขนาดใหญ่
- บันทึก `<ชื่อคลิป>_cover.jpg` ข้างไฟล์คลิป ไม่ทับไฟล์เดิม

## ไฟล์ที่เกี่ยวข้อง

- **Skill หลัก:** [SKILL.md](../../skills/filmcraft-clip-covers/SKILL.md)
- **สคริปต์ทำปก:** [make_covers.py](../../skills/filmcraft-clip-covers/scripts/make_covers.py)
- **สคริปต์ดูเฟรม:** [frame_sheet.py](../../skills/filmcraft-clip-covers/scripts/frame_sheet.py)

## เชื่อมโยง

- [[index]] — ดัชนี skill ทั้งหมด
- [[skills/filmcraft-render-video]] — export คลิปก่อนทำปก
