# ffmpeg-skill (third-party)

สกิลจาก [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) (MIT) เป็นชุดสคริปต์ Python + FFmpeg 41 เครื่องมือ ทำงานในเครื่องทั้งหมด ไม่ใช้คลาวด์

- รายละเอียด: [SKILL.md](../../skills/ffmpeg-skill/SKILL.md), ที่มาและสิ่งที่คัดลอก: [VENDORED.md](../../skills/ffmpeg-skill/VENDORED.md)
- ใช้ในทีมนี้: ตรวจไฟล์ก่อนส่ง (`check.py <mp4> --platform youtube` / `youtube-shorts`), ดูข้อมูลไฟล์ (`probe.py`), loudness, ตัด/ต่อ/ซับแบบไม่ผ่าน FilmCraft
- บนเครื่องนี้ให้รันด้วย `uv run --no-sync python skills/ffmpeg-skill/scripts/<ชื่อ>.py` (ใน SKILL.md เขียนว่า `python3`; หากใช้ Whisper ในเครื่องผ่าน `_common/asr.py` ให้ใช้ `uv run --group asr`)
- ทดสอบแล้วกับ `Katy404_Day51_9x16_final.mp4`: `check.py --platform youtube-shorts` ผ่าน 12 ข้อ (เตือน 1 ข้อเรื่องไม่มีแทร็กซับแยก ซึ่งปกติเพราะซับฝังในภาพ)
- งานตัดต่อหลักยังใช้ FilmCraft ตามสกิล `filmcraft-*`; ffmpeg-skill เป็นเครื่องมือเสริม
