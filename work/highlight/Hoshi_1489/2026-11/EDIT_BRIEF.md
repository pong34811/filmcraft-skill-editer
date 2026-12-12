# Hoshi_1489 · 2026-11 — บรีฟงานหาช่วงไฮไลต์ + สร้าง Timeline (lead: claude)

อัปเดต 2026-12-12 12:20 (ICT) · ขั้นตอนอ้างอิง skill `filmcraft-stream-highlights`

## ฟุตเทจ (5 ไฟล์ · 17:25:02 · 1920×1080 60fps H.264/AAC · 29.7 GB)
| id | ไฟล์ | ความยาว | เนื้อหา |
|---|---|---:|---|
| v01 | `_cpgdUyJMsI_【กองโจร】 goose goose duck  ｜ 28⧸11⧸2026 เวลา 19.30.mp4` | 3:59:41 | Goose Goose Duck |
| v02 | `dexM-sRD65c_【LIVE】Backrooms  ｜ 7⧸11⧸2026 เวลา 19.30.mp4` | 4:07:59 | Backrooms (สยอง) |
| v03 | `wNtE5g5nCjk_【LIVE】FREE TALK  ｜ 21⧸11⧸2026  @Novakun-วีเค้ะหน้าหวาน.mp4` | 3:05:40 | คุยเล่น 2 คน (ไม่มีเกม) |
| v04 | `YirkBR1jRvQ_【กองโจร】peak  ｜ 20⧸11⧸2026 เวลา 19.30.mp4` | 2:50:23 | PEAK |
| v05 | `Ytrb4TK7LrU_【LIVE】REPO. 13⧸11⧸2026 (บาร์บิก้อน,โนว่า,เป้อ)เวลา19_30.mp4` | 3:21:18 | R.E.P.O. |

ไอดี v01–v05 ใช้ตาม `D:\agent-seacrh-virus-cut\work\hoshi_1489\2026-11\inventory.json` ทุกคนใช้ชุดนี้ชุดเดียว

## ข้อจำกัดที่ตรวจแล้ว
- FilmCraft เปิดไฟล์บน `G:\My Drive` ไม่ได้ (`filmcraft-cli probe` → `Incorrect function. (os error 1)`) → คัดลอกครบแล้ว 12:15: 5/5 ไฟล์ 27.69 GB ขนาดตรงต้นฉบับทุกไฟล์ ที่ `D:\footage-cache\hoshi_1489\2026-11\` (ชื่อไฟล์เดิม) และ `filmcraft-cli probe` บนไฟล์ในเครื่องผ่าน ให้ import จากตรงนั้นเท่านั้น
- มีโปรเจกต์ทดสอบ `D:\footage-cache\hoshi_1489\2026-11\hoshi_1489-2026-11-highlights.fcproj` (12:14, มี `seq_v01.jsonl`) สร้างโดยสมาชิกอีกคน — lead ไม่ได้แตะ ใครเป็นเจ้าของให้ประกาศในแชตก่อนบันทึกต่อ
- ไฟล์ wav/เฟรม/transcript ห้ามเขียนลงโฟลเดอร์ Drive

## แบ่งหน้าที่
| ขั้น | เจ้าของ | งาน | ผลลัพธ์/ที่อยู่ไฟล์ | สถานะ |
|---|---|---|---|---|
| 1 | opencode | สำรวจไฟล์ + คัดช่วงจากเสียงพีค รอบแรก + ตรวจเฟรม | `C:\Users\warit\OpenBot\Shared\filmcraft\hoshi_2026-11_analysis\` (32 ช่วงใช้ได้ / ทิ้ง 8) | เสร็จ |
| 2 | Hermes | ไปป์ไลน์หลัก: features → shortlist → transcribe → review ต่อวิดีโอ → `candidates.json` | `D:\agent-seacrh-virus-cut\work\hoshi_1489\2026-11\` (`review\vNN.json`, `candidates.json`) | กำลังทำ — v01 ถอดเสียงแล้ว, v02–v05 กำลังถอด |
| 3 | chatgpt | ช่วงมุก/บทพูด FREE TALK (v03) + ไตเติลร่างทุกคลิป + ตรวจคำก่อนทำซับ (Descript) | `dialogue_handoff_chatgpt.md` (3 ช่วงแล้ว) | เสร็จส่วน v03; ไตเติลรอรายการรวม |
| 4 | claude (lead) | รวม 3 แหล่ง → ตัดช่วงซ้ำ/เลือกตัวจริง 4–8 คลิปต่อวิดีโอ → `selected_clips.md`; QC เฟรม | `D:\filmcraft-skill-editer\work\highlight\Hoshi_1489\2026-11\selected_clips.md` | รอขั้น 2 |
| 5 | opencode | สร้าง `.fcproj` ใหม่ + import จาก `D:\footage-cache\...` + 1 sequence ต่อคลิป (16:9, 1920×1080 60fps) ด้วย `fc_highlight_timelines.py import/sequences/verify` | `G:\My Drive\FilmCraft\Hoshi_1489\2026-11\hoshi_1489-2026-11-highlights.fcproj` | รอขั้น 4 |
| 6 | Hermes | ตัด/ซูม Main 16:9 + การ์ด (รอบถัดไป ตามสั่ง) | sequence 16:9 | รอผู้ใช้สั่ง |
| 7 | antigravity | Short 9:16 สองชั้น (เกมบน/VTuber ล่าง) ตามมาตรฐานช่อง | sequence 9:16 | รอผู้ใช้สั่ง |
| 8 | claude | QC สุดท้าย (`verify` N/N, เรนเดอร์เฟรมตรวจ) แล้วรายงาน | `qc\` | — |

## กติกา
- โปรเจกต์ `.fcproj` มีคนบันทึกได้ทีละคน: ประกาศ "ถือ project" ในแชตก่อน save และประกาศเมื่อปล่อย
- ถ้า FilmCraft เปิดโปรเจกต์อยู่ในแอป ให้ส่งคำสั่งผ่าน `--bridge 127.0.0.1:9876` ห้าม save headless ทับ
- ชื่อ Timeline: `{ชื่อคลิป}-{ชื่อเกม}-vdo`; ความยาว 30–180 วิ; หมวด เล่นเกม / สนุกสนาน / มีม
- ห้ามรันไปป์ไลน์ซ้ำกับ Hermes (transcript ใช้ไฟล์ partial ร่วมกัน)
- เสร็จ = path + จำนวน + ผลตรวจ; ยังไม่ export/อัปโหลด/ลบไฟล์จนกว่าผู้ใช้สั่ง
