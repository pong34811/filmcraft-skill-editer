# filmcraft-stream-highlights

หาช่วงน่าสนใจจากไลฟ์ยาวหลายชั่วโมง แล้วสร้าง Timeline หนึ่งอันต่อหนึ่งคลิปใน `.fcproj` เดียว ใช้ได้ทุกช่อง

## หน้าที่หลัก

- ทำรายการฟุตเทจทั้งโฟลเดอร์ โดยไม่แก้ไฟล์ต้นฉบับ
- หาช่วงยาว 30 วินาที–3 นาที แบ่งเป็นเล่นเกม สนุก meme และพูดคุย จากเสียง บทพูด ภาพ และแชต (ถ้ามีข้อความมากพอ)
- ให้คะแนน 0–100 จากพลังงาน เหตุการณ์ ปฏิกิริยา และดูรู้เรื่องในตัวเอง แล้วเรียงให้ผู้ใช้เลือก
- ใช้โปรไฟล์ของแต่ละเกมช่วยตัดสิน เช่น PEAK, R.E.P.O., Goose Goose Duck และช่วงพูดคุย
- สร้าง Timeline ด้วย `fc_highlight_timelines.py` แล้วตรวจจำนวนและความยาวด้วยคำสั่ง `verify`
- เก็บ `.fcproj`, `candidates.json` และ `highlights_report.md` ไว้ในโฟลเดอร์ฟุตเทจที่สั่งงาน

สกิลนี้ไม่ใส่ซับ การ์ด ซูม หรือ BGM และไม่ export ส่วนบทถอดเสียงใช้เลือกช่วงเท่านั้น ห้ามนำไปทำซับโดยไม่ตรวจ

## ไฟล์ที่เกี่ยวข้อง

- **Skill หลัก:** [SKILL.md](../../skills/filmcraft-stream-highlights/SKILL.md)
- **โปรไฟล์เกมและหัวข้อ:** [topics/README.md](../../skills/filmcraft-stream-highlights/references/topics/README.md)
- **หลักเลือกคลิปให้คนดูจบ:** [retention-youtube.md](../../skills/filmcraft-stream-highlights/references/retention-youtube.md)
- **วิธีให้คะแนนและใช้แชต:** [streamladder-clipgpt.md](../../skills/filmcraft-stream-highlights/references/streamladder-clipgpt.md)
- **สคริปต์สร้าง Timeline:** [fc_highlight_timelines.py](../../skills/filmcraft-stream-highlights/scripts/fc_highlight_timelines.py)

## เชื่อมโยง

- [[index]] — ดัชนี skill ทั้งหมด
- [[skills/youtube-downloader]] — โหลดไลฟ์มาเป็นฟุตเทจก่อนเริ่ม
- [[skills/filmcraft-workflow-edit]] — ตัดคลิปที่เลือกให้น่าดู
- [[skills/filmcraft-thai-subtitles]] — ใส่ซับไทย
- [[skills/filmcraft-project-export]] — export และปิดงานทั้งชุด
