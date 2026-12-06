# filmcraft-project

หน้านี้สรุปการใช้งาน skill **FilmCraft Project Setup** สำหรับสร้างโปรเจกต์ `.fcproj` ใหม่แบบ headless ด้วย `filmcraft-cli.exe` (v0.21.0)

## หน้าที่หลัก

- ตรวจสอบว่ามี `.fcproj` ของงานอยู่แล้วหรือไม่ใน **โฟลเดอร์เดียวกับ footage ต้นฉบับ** (`<footage_dir>`) ก่อน (ใช้ `C:\Users\pc-server\OpenBot\Shared\filmcraft\projects\` เฉพาะกรณีงานที่ไม่ได้ระบุโฟลเดอร์ footage) ถ้ามีไฟล์เดิมอยู่แล้วให้ใช้ต่อ ห้ามสร้างซ้ำ
- เก็บไฟล์ที่เกี่ยวข้องกับงานตัดต่อ (เช่น `.fcproj`, `_setup.jsonl`, รูปภาพประกอบ) ไว้ในโฟลเดอร์เดียวกับ footage ต้นฉบับ
- ตรวจข้อมูลไฟล์ต้นฉบับด้วย `filmcraft-cli.exe probe`
- สร้าง Footage bin, import สื่อต้นฉบับ และสร้าง sequence ขนาด `1920×1080` (16:9) หรือ `1080×1920` (9:16) ที่ `60 fps`
- บันทึก `.jsonl` สำหรับสร้างโปรเจกต์ไว้คู่กับไฟล์ `.fcproj`
- เปิด active sequence ด้วย `exec sequence.open` ก่อนส่งต่อให้ขั้นตอนตัดต่อ/export

## ไฟล์ที่เกี่ยวข้อง

- **Skill หลัก:** [SKILL.md](../../skills/filmcraft-project/SKILL.md)
- **สคริปต์:** [new_filmcraft_project.py](../../skills/filmcraft-project/scripts/new_filmcraft_project.py)

## เชื่อมโยง

- [[index]] — ดัชนี skill ทั้งหมด
- [[graph]] — กราฟความรู้ใน Obsidian
- [[README]] — คำอธิบายระบบ wiki
- [[skills/filmcraft-square]] — ต่อยอดทำ Zoom Focus VTuber และกล่องสี่เหลี่ยมใน `16:9` / `9:16`
