# โปรไฟล์เกม / หัวข้อไลฟ์ (ใช้ทุกงานหาไฮไลต์)

งานหาไฮไลต์จากไลฟ์เป็นงานประจำ ไฟล์ในโฟลเดอร์นี้คือความรู้ที่สะสมต่อเกม/หัวข้อ เพื่อให้รอบถัดไปไม่ต้องเริ่มใหม่
อ่านไฟล์ของเกมที่ตรงกับฟุตเทจ **ก่อน** เขียน `job.json` และก่อนส่งบรีฟให้ผู้รีวิว

| หัวข้อ | ไฟล์ | คำในชื่อไฟล์ไลฟ์ | ชื่อเกมใน Timeline | งานที่เคยทำ |
|---|---|---|---|---|
| Goose Goose Duck | [goose-goose-duck.md](goose-goose-duck.md) | `goose goose duck` | `Goose Goose Duck` | Hoshi_1489 2026-11 (v01), Armigon 2026-11 (v01) |
| Backrooms | [backrooms.md](backrooms.md) | `Backrooms` | `Backrooms` | Hoshi_1489 2026-11 (v02), Hoshi 2026-10, Armigon 2026-11 (v08) |
| PEAK | [peak.md](peak.md) | `peak` | `PEAK` | Hoshi_1489 2026-11 (v04), Armigon 2026-11 (v04) |
| R.E.P.O. | [repo.md](repo.md) | `REPO` | `R.E.P.O.` | Hoshi_1489 2026-11 (v05), Armigon 2026-11 (v07) |
| FREE TALK (คุยเล่น ไม่มีเกม) | [free-talk.md](free-talk.md) | `FREE TALK` | `FREE TALK` | Hoshi_1489 2026-11 (v03), Aommimama 2026-11 (คลิป talk), Armigon 2026-11 (v02, v03) |
| League of Legends | [league-of-legends.md](league-of-legends.md) | `L` ท้ายชื่อไลฟ์ | `League of Legends` | Aommimama 2026-11 |
| Minecraft | [minecraft.md](minecraft.md) | `Minecraft Server Dreamlight` | `Minecraft` | Aommimama 2026-11 |
| Castle Crashers | [castle-crashers.md](castle-crashers.md) | `Castle Crashers` | `Castle Crashers` | Aommimama 2026-11 |
| ROB RUN | [rob-run.md](rob-run.md) | `ROB RUN` | `ROB RUN` | Aommimama 2026-11 |
| Cakey's Twisted Bakery | [cakeys-twisted-bakery.md](cakeys-twisted-bakery.md) | `Cakey's Twisted Bakery` | `Cakey's Twisted Bakery` | Aommimama 2026-11 |
| Chamber Survival | [chamber-survival.md](chamber-survival.md) | `Chamber Survival` | `Chamber Survival` | Aommimama 2026-11 |
| Phasmophobia | [phasmophobia.md](phasmophobia.md) | `Phasmophobia` | `Phasmophobia` | Armigon 2026-11 (v09) |
| RLcraft | [rlcraft.md](rlcraft.md) | `RLcraft` | `RLcraft` | Armigon 2026-11 (v06) |
| Cat Mail Co | [cat-mail-co.md](cat-mail-co.md) | `Cat Mail Co` | `Cat Mail Co` | Armigon 2026-11 (v05) |
| Aniimo | [aniimo.md](aniimo.md) | `Aniimo` | `Aniimo` | Armigon 2026-11 (v10) |

## กติกาที่ใช้กับทุกหัวข้อ

1. **ใส่ `GAME_OVERRIDES` ใน `job.json` ทุกครั้ง** (key = คำในชื่อไฟล์, value = ชื่อเกมใน Timeline) ไม่งั้นผู้รีวิวตั้งชื่อเกมเอง
   งาน 2026-11 ไม่ได้ใส่ → PEAK กลายเป็น `survival-coop` และ FREE TALK กลายเป็น `LIVE` ในชื่อ Timeline 12 อัน
   ```json
   "GAME_OVERRIDES": {"goose goose duck": "Goose Goose Duck", "Backrooms": "Backrooms", "peak": "PEAK", "REPO": "R.E.P.O.", "FREE TALK": "FREE TALK"}
   ```
   (`peak` เป็นคำสั้น ตรวจว่าไม่ชนชื่อไฟล์อื่นในงานเดียวกัน)
2. ชื่อไฟล์ไลฟ์ไม่ใช่ความจริงเสมอ: ไลฟ์ชื่อเกมหนึ่งอาจมีเกมอื่นปน (Hoshi 2026-10: ไฟล์ Backrooms มีเกมอื่น) ให้ผู้รีวิวใส่ `game` ต่อคลิปจากภาพจริง
3. เลย์เอาต์ช่อง Hoshi_1489 ทุกเกม: VTuber มุมขวาล่าง (ราว x 1500–1920, y 560–1080), แชตคอลัมน์ซ้ายบน — ตัด 9:16 ใช้มาตรฐาน 2 ชั้นของ `filmcraft-square` Mode B ได้ ยกเว้น FREE TALK
4. ผู้ใช้ปรับขอบคลิปเองในแอปหลังได้ Timeline (2026-11: ปรับ 10/11 คลิป บางคลิปยาวขึ้น บางคลิปสั้นลง) เพราะเวลา Whisper หยาบราว 30 วิ — รายงานว่าเป็นจุดตัดคร่าว ๆ ไม่ใช่ล็อกแล้ว
5. เมื่อผู้ใช้ลบหรือแก้คลิปของหัวข้อไหน ให้จดในไฟล์หัวข้อนั้น ส่วน "ผู้ใช้ชอบ/ไม่ชอบ" พร้อมวันที่

## อัปเดตไฟล์เหล่านี้เมื่อไร

- จบทุกงาน: เพิ่มแถว "งานที่เคยทำ" + คลิปที่ผู้ใช้เก็บ/ลบ + ปัญหาใหม่ที่เจอ
- เจอเกมใหม่: คัดลอกไฟล์เกมที่ใกล้ที่สุด แก้ทุกหัวข้อ แล้วเพิ่มแถวในตารางด้านบน
