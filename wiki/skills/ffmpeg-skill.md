# ffmpeg-skill (third-party)

สกิลจาก [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) (MIT) รุ่น 5.5.2 เป็นโปรแกรม Rust ที่เรียก FFmpeg มีคำสั่งหลัก `edit` และเครื่องมือย่อย 41 ตัว ประมวลผลวิดีโอในเครื่อง ไม่ใช้คลาวด์

- รายละเอียด: [SKILL.md](../../skills/ffmpeg-skill/SKILL.md), ที่มา สิ่งที่แก้ และ breaking changes จากรุ่น 4: [VENDORED.md](../../skills/ffmpeg-skill/VENDORED.md)
- เรียกด้วย `npx -y ffmpeg-skill@5.5.2 <คำสั่ง>` ต้องมี Node.js และ `ffmpeg` ใน PATH; ครั้งแรกต้องต่อเน็ตเพื่อดาวน์โหลดโปรแกรม
- ห้ามเรียก `npx ffmpeg-skill` โดยไม่ใส่คำสั่ง เพราะจะรัน `setup` และติดตั้งลงโฟลเดอร์ของ agent ทุกตัว
- ใช้ `check <ไฟล์> --platform shorts` ตรวจไฟล์ก่อนส่ง ถ้าไม่ระบุ platform จะวัดค่าอย่างเดียวโดยไม่ตัดสิน
- งานตัดต่อหลักยังใช้ FilmCraft ตามสกิล `filmcraft-*` และซับไทยใช้ `filmcraft-thai-subtitles`; ffmpeg-skill เป็นเครื่องมือเสริม
