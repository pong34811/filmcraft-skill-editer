# filmcraft-mcp-setup

หน้านี้สรุปการติดตั้งและตั้งค่า **FilmCraft MCP Server** และ **Control Server** เพื่อให้ Agent (OpenBot, Hermes, Claude, Antigravity) สามารถเปิดโปรเจกต์ `.fcproj` ในหน้าต่างแอป FilmCraft และสั่งงานแบบ live (`--bridge`) ได้อัตโนมัติ

## องค์ประกอบหลัก

- **FilmCraft App:** `C:\Program Files\FilmCraft\filmcraft.exe` (ต้องเปิดด้วย `--control 9876`)
- **FilmCraft CLI:** `C:\Program Files\FilmCraft\filmcraft-cli.exe` (เชื่อมต่อผ่าน `--bridge 127.0.0.1:9876`)
- **FilmCraft MCP Server:** `C:\Users\pc-server\tools\filmcraft-mcp-server\dist\bundle.cjs`
- **สคริปต์ช่วยเปิด/เช็กสถานะ:** [filmcraft_control.py](../../skills/filmcraft-thai-subtitles/scripts/filmcraft_control.py)
- **Skill หลัก:** [SKILL.md](../../skills/filmcraft-mcp-setup/SKILL.md)

## การตั้งค่าสำคัญ

1. เก็บ token 64 hex ไว้ที่ `%LOCALAPPDATA%\hermes\filmcraft-control-token`
2. ตั้งค่า Windows User Environment Variables:
   - `FILMCRAFT_CONTROL_TOKEN` = ค่าในไฟล์ token
   - `FILMCRAFT_CONTROL_PORT` = `9876`
3. ลงทะเบียน MCP server ระดับผู้ใช้ให้ Claude Code, OpenCode และ Hermes ตามขั้นที่ 3 ของ [SKILL.md](../../skills/filmcraft-mcp-setup/SKILL.md) โดย Hermes ต้องส่งต่อ token ด้วย `--env`
4. ส่ง `WM_SETTINGCHANGE` (`Environment`) และ **Restart** แอป Agent/Host (OpenBot, Hermes, Claude, IDE) เพื่อให้ process ใหม่รับค่าตัวแปร ส่วน OpenCode ให้รัน `opencode service restart` ด้วย
5. เปิดโปรเจกต์ผ่าน `filmcraft_control.py launch --project "<path>.fcproj"` และตรวจสอบด้วย `filmcraft-cli.exe --bridge 127.0.0.1:9876 inspect project --compact`

## ข้อควรระวัง

- โปรแกรม Agent ที่เปิดค้างอยู่ก่อนตั้งค่าจะไม่เห็น User Environment Variables ใหม่จนกว่าจะ Restart
- ถ้าเปิด FilmCraft แบบดับเบิลคลิกปกติ (ไม่มี `--control`) จะไม่สามารถควบคุมผ่าน `--bridge` ได้ ต้อง Save และปิดหน้าต่างเดิมก่อนเปิดใหม่ด้วย `--control 9876`

## เชื่อมโยง

- [[index]] — ดัชนี skill ทั้งหมด
- [[graph]] — กราฟความรู้ใน Obsidian
- [[README]] — คำอธิบายระบบ wiki
