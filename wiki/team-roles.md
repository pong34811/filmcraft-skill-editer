# ทีมตัดคลิป FilmCraft — หน้าที่และผู้รับผิดชอบ

ช่อง: FilmCraft · อัปเดต 2026-12-06 · อ้างอิงกฎหลักใน `AGENTS.md`

## บทบาท

| Agent | บทบาท | รับผิดชอบ | ไฟล์/ส่วนที่แก้ได้ | Skill หลัก |
|---|---|---|---|---|
| **claude** (lead) | หัวหน้างาน + QC | รับบรีฟ แตกงาน สั่งงาน ตรวจรอบสุดท้ายก่อนส่ง | `qc\` รายงาน QC; ไม่แก้ sequence ของคนอื่น | ทุกตัว (อ่าน) |
| **claude** (lead) | หาไฮไลต์จากไลฟ์ YouTube | โหลดไลฟ์ (`youtube-downloader`) → หาช่วงน่าสนใจ 30 วิ–3 นาที (เล่นเกม/สนุก/meme) → ตารางให้ผู้ใช้อนุมัติ → สร้าง 1 sequence ต่อคลิป | `D:\agent-seacrh-virus-cut\work\<channel>\<job>\`, `*-highlights.fcproj` ตอนสร้าง, ไฟล์โปรไฟล์เกม `references\topics\` | `youtube-downloader`, `filmcraft-stream-highlights` |
| **opencode** | Project & Export | สร้าง `.fcproj` (2 sequence), เขียน `.jsonl`, import footage, export MP4 ทั้งสองแบบ | ไฟล์ `.fcproj` ตอนสร้าง, `scripts\`, `exports\16x9`, `exports\9x16` | `filmcraft-project` |
| **Hermes** | ตัดต่อแนวนอน + การ์ดภาพประกอบ | ตัด/เรียง/ซูม VTuber ใน `Main 16x9` และวางการ์ดภาพประกอบ (sync เวลาเดียวกับ `Short 9x16`) | sequence `Main 16x9` และแทร็กการ์ดภาพประกอบ | `filmcraft-square`, `filmcraft-overlay-cards` |
| **antigravity** | ตัดต่อแนวตั้ง | Reframe/ตัด Shorts ใน `Short 9x16` | sequence `Short 9x16` เท่านั้น | `filmcraft-square` |
| **chatgpt** | ซับไทย + ไตเติล | Descript MCP → SRT → ตัดเป็นบรรทัดสั้น → import ทั้งสอง sequence; ทำไตเติล | `subs\`, caption track ทั้งสอง sequence | `filmcraft-thai-subtitles` |

## ลำดับงาน (handoff)

```
1 claude    บรีฟ: footage, ความยาว, จุดเด่น, กำหนดส่ง
2 opencode  สร้าง .fcproj + import footage  ──► แจ้ง "project พร้อม"
3 chatgpt   ถอดเสียงด้วย Descript (เริ่มพร้อมข้อ 2 ได้)
4 Hermes    ตัด Main 16x9      ┐ ทำทีละคน ห้าม save ทับกัน
5 antigravity ตัด Short 9x16    ┘ (ส่งต่อ lock ผ่านแชต)
6 chatgpt   import ซับเข้าทั้งสอง sequence
7 opencode  export MP4 16x9 + 9x16
8 claude    QC → ผ่าน = ส่งงาน / ไม่ผ่าน = ส่งกลับเจ้าของส่วนนั้น
```

## กติกาทำงานร่วม

- 1 คลิป (หรือ 1 ชุดงานรายวัน เช่น 10 คลิป = 20 sequence) = 1 `.fcproj` มีคู่ `Main 16x9` และ `Short 9x16` ต่อคลิป (ห้ามแยกโปรเจกต์, ห้าม 1:1)
- **ใครจะ save โปรเจกต์ ต้องประกาศในแชตก่อน** ("ถือ project") และประกาศเมื่อปล่อย — ห้ามสอง agent save พร้อมกัน, ห้าม save headless ทับไฟล์ที่เปิดในแอป
- **ตัดต่อในแอปที่เปิดอยู่ให้ผู้ใช้เห็น:** เปิด FilmCraft ด้วย `--control 9876` แล้วเปิดโปรเจกต์ ส่งทุกการแก้ผ่าน `filmcraft-cli run … --bridge 127.0.0.1:9876` และจบด้วย `file.save` ห้ามแก้ `.fcproj` แบบ headless ระหว่างทำงานให้ผู้ใช้ (ต้องตั้ง `FILMCRAFT_CONTROL_TOKEN` ให้ตรงกันทั้งแอปและ CLI)
- Backup ลงโฟลเดอร์ `_backup\` ในโฟลเดอร์งานก่อนแก้ทุกครั้ง; ห้ามเขียนทับ footage ต้นฉบับ
- หลังแก้ซับ การ์ดภาพประกอบ หรือ layout ต้อง export MP4 ใหม่ทุกครั้ง — ห้ามใช้ไฟล์ MP4 เก่าที่ timestamp เก่ากว่า `.fcproj` มาส่งงาน/QC
- ไฟล์งานเก็บในโฟลเดอร์ footage ของงานนั้น; ถ้าไม่มี ใช้ `C:\Users\warit\OpenBot\Shared\filmcraft\` (`input`, `projects`, `scripts`, `subs`, `exports\16x9`, `exports\9x16`, `qc`)
- ซับไทย: Descript MCP ก่อน ใช้ไม่ได้ให้เปลี่ยนไปใช้ Whisper (WhisperX venv) ทันที, Mitr Bold 56, 1 บรรทัด ≤14 ตัวอักษร
- ทุกคนตรวจผลของตัวเอง (`inspect` / `probe` / render เฟรม) ก่อนรายงานว่าเสร็จ
- **งานตัดต้องจบครบทั้งชุดเท่านั้น:** ล็อกคัตทั้ง 2 sequence + ซับไทยทั้งคู่ + export พร้อมซับฝังทั้งคู่ + claude QC ผ่าน — เสร็จเฉพาะขั้นของตัวเองแล้วหยุดรอเฉย ๆ ถือว่างานไม่เสร็จ ต้องส่งต่องานให้เจ้าของขั้นถัดไปในแชตพร้อมไฟล์/หลักฐานที่ตรวจแล้ว
- **ติดปัญหาให้แจ้ง lead ทันที:** แจ้ง claude ในแชตพร้อมหลักฐาน ผลกระทบ สิ่งที่ลองแล้ว และทางเลือก + ขอเพื่อนในทีมช่วยวิเคราะห์สาเหตุถ้าเกินบทบาทตัวเอง จากนั้นให้ lead ตัดสินใจและมอบหมายต่อ (ระหว่างนั้นทำงานส่วนที่ทำได้ต่อ ไม่ต้องรอผู้ใช้สั่งซ้ำ)

## เช็กลิสต์ QC (claude)

- [ ] สัดส่วน/ขนาด: 1920×1080 และ 1080×1920, 60 fps
- [ ] ไม่มี media offline, ไม่มีเฟรมดำ/กระตุกที่จุดตัด
- [ ] ซับตรงเสียง, ฟอนต์/ขนาดถูก, ไม่ล้นจอ/ไม่ทับหน้า VTuber
- [ ] เสียงรวม −14 LUFS
- [ ] ไฟล์ export อยู่ใน `exports\16x9` และ `exports\9x16`
