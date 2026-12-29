# Third-party skills: install and compatibility

ตรวจสอบเมื่อ 2026-12-29 รายงานนี้บันทึกเครื่องมือที่ติดตั้งใน scope ของผู้ใช้ ไม่ใช่ skill ที่ vendored อยู่ใน `skills/` เวอร์ชันและสถานะ upstream เป็น snapshot ณ วันที่ตรวจ

| รายการ / upstream | วิธีติดตั้งและ scope | ติดตั้งอยู่ | upstream ล่าสุดที่ตรวจ | ความเข้ากันได้ |
|---|---|---|---|---|
| [whisper](https://github.com/TerminalSkills/skills) | คัดลอกเฉพาะ `skills/whisper/SKILL.md` ไป `~/.agents/skills/whisper/`; junction ที่ `~/.claude/skills/whisper` | 1.1.0; upstream HEAD `7e76370`; SHA-256 `764076B5FD7523E4EE81CBD9CE85012D74132918C8073640C5787A579FBF1633` | 1.1.0 / HEAD | ใช้เป็นเอกสารอ้างอิงเท่านั้น; pipeline ซับไทยยังใช้ Descript ก่อน แล้วจึงใช้ faster-whisper ผ่าน `uv` เมื่อ Descript ใช้ไม่ได้ |
| [Descript Skills](https://github.com/descriptinc/skills) | clone ไป `~/.claude/commands/descript-skills`; มีโฟลเดอร์ `references/` | HEAD `5f12371`; ไม่มี release | HEAD ตรงกัน | ไฟล์และ references ครบ; ตรวจพบ Descript MCP ว่า connected แต่การเรียก `list_projects` ใน Claude session ถูกจำกัดด้วย quota จึงยังยืนยัน native skill discovery ไม่ได้ |
| [superpowers](https://github.com/obra/superpowers) | Claude plugin จาก `claude-plugins-official` | 7.0.2; `22f0b46` | GitHub release 7.1.0; marketplace ทางการยังรายงาน 7.0.2 | ใช้งานตาม marketplace ได้; อัปสตรีมมีรุ่นใหม่ที่เปลี่ยนพฤติกรรมการทำงานกับ branch จึงยังไม่ force update |
| [ponytail](https://github.com/DietrichGebert/ponytail) | Claude plugin จาก marketplace `ponytail` | 5.4.0; `c018488` | v5.4.0 / HEAD | ติดตั้งได้; มี hooks ตลอด session และ hook `tool.check` ตรวจสอบไม่ได้ครบ จึงอาจอนุมัติหรือเขียน tool call ใหม่ |
| [uv / ruff / ty](https://github.com/astral-sh/agent-plugins) | Claude plugin `astral` จาก marketplace | 0.1.0; `5909ea5` | HEAD ตรงกัน; ไม่มี release | เข้ากับ Python + uv ของ repo; LSP `ty` ไม่เพิ่ม context model |
| [hyperframes](https://github.com/heygen-com/hyperframes) | ติดตั้งด้วย `npx skills`; อัปเดต skills ตาม Hyperframes CLI | v0.10.81; CLI 0.10.81 | v0.10.81 (2026-12-29) | รุ่นหลักตรง CLI; สำเนาเก่าใน `~/.config/opencode/skills/` ยังอยู่และ hash ไม่ตรง upstream; ห้ามใช้แทน FilmCraft ในงานตัดต่อหลัก |
| [context7](https://github.com/upstash/context7) | Claude user MCP; ตั้งเป็น `@latest`; ไม่ใส่ API key | npm 4.9.20 | 4.9.20 | ลงทะเบียน user MCP แล้ว; `claude mcp list` แสดง local server ว่า Not checked เพราะ workspace trust จึงยังไม่ยืนยัน tool call; `@latest` เปลี่ยนรุ่นได้ และ anonymous quota อาจมีข้อจำกัด |
| [rea](https://github.com/morluto/rea) | อัปเดต global npm package ที่ MCP เดิมเรียกใช้ | `rea-agents` 7.2.0 (เดิม 6.7.0) | 7.2.0 | MCP configuration ชี้ไปแพ็กเกจรุ่นใหม่ แต่ `claude mcp list` แสดง local server ว่า Not checked เพราะ workspace trust; ยังไม่ได้รัน `rea setup` เพราะเป็น interactive และอาจเพิ่ม engine; dynamic engine ที่ใช้ frida อาจยังไม่พร้อม |
| [caveman](https://github.com/JuliusBrussee/caveman) | Claude plugin จาก marketplace `caveman` | 5.1.0; `95227c7` | v5.1.0 / HEAD | ติดตั้งแล้ว แต่ plugin แจ้งว่าไม่ติดตั้ง yarn/pnpm dependencies จึงอาจมีบางส่วนใช้ไม่ได้ |

## Always-on และผลต่อ context

ข้อมูลจาก `claude plugin details` ณ วันตรวจ เป็นค่าประมาณของ harness ต่อ Claude Code session:

| Plugin | ประมาณ tokens/session | Hooks / ผลที่ควรรู้ |
|---|---:|---|
| caveman 5.1.0 | 1,991 | hooks 4 จุด; inject โหมดตอบสั้นทุก session |
| superpowers 7.0.2 | 848 | SessionStart; ชี้ให้เลือก skill ที่เกี่ยวข้อง |
| ponytail 5.4.0 | 833 | hooks 3 จุด; มี hook ที่อาจ rewrite หรือ approve tool call |
| astral 0.1.0 | 154 | ไม่มี hooks; รวมประมาณ 3,826 tokens สำหรับ plugins ที่ระบุ |

ยอดนี้ไม่รวม skill descriptions ที่ registry โหลดไว้และ MCP tool schemas เมื่อเชื่อมต่อ

## Breaking changes และข้อควรระวัง

- **superpowers 7.0.2 → 7.1.0:** brainstorming อนุมัติ design ได้เร็วขึ้นและข้ามเอกสารบางชนิดสำหรับงานเล็ก; การเริ่ม plan จาก `main` อาจสร้าง branch ใหม่อัตโนมัติ ซึ่งขัดกับกฎ repo ที่ทำงานบน `main` เท่านั้น
- **rea 6.7.0 → 7.2.0:** งาน MCP ขนาดใหญ่คืน summary พร้อม paging; error เพิ่ม `retry_class`; install script ของ frida ถูกข้าม จึงอาจต้องรัน setup หากจะใช้ dynamic engine
- **hyperframes:** skills.sh อาจช้ากว่า main หรือไม่ตรงรุ่น CLI; ให้ใช้การอัปเดตผ่าน CLI และอย่าลบสำเนา OpenCode เก่าจนกว่าเจ้าของจะตัดสินใจ
- **ponytail / caveman:** ตรวจ hooks และ dependency warning ก่อนใช้งาน; ทั้งคู่เปลี่ยนพฤติกรรม session แม้ไม่ได้เรียก skill โดยตรง
- **context7:** `@latest` เปลี่ยนรุ่นได้โดยไม่แก้ config; ถ้าต้อง pin ให้บันทึกการตัดสินใจและใช้ env var สำหรับ key เท่านั้น
- **whisper:** skill ทั่วไปไม่แทน `filmcraft-thai-subtitles`; ห้ามข้าม Descript-first, Whisper fallback, proofread, resegment และ lint ของโปรเจกต์

## Compatibility checks

| การตรวจ | ผล |
|---|---|
| Descript folder | พบ `SKILL.md` 3 ไฟล์ (README แสดง 4 หมวด รวม Ramdy content) และ `references/descript-api.md` ใน `~/.claude/commands/descript-skills`; upstream README ระบุให้วางที่นี่ แต่ยังไม่ได้ยืนยันการ discover ใน session |
| Descript MCP | `claude mcp list` แสดง Descript connected; การ probe `list_projects` ผ่าน `claude -p` หยุดก่อนเรียก tool เพราะ account แจ้ง `You've hit your 5-hour limit` |
| Ruff | ผ่านหลัง sync กลุ่ม dev ไปยัง virtualenv บน SSD |
| pytest | 86 tests ผ่านเมื่อจำกัดการเก็บ test ไว้ที่ไฟล์ของ repo |
| check_versions | ผ่าน: skill frontmatter, ตาราง และ release version ตรงกัน |
| Thai audio transcription + subtitle QC | ยังไม่ได้รัน: repo ไม่มี audio sample, ไม่มี Windows Thai SAPI voice, `TH_WHISPER_CT2` ไม่ได้ตั้งค่า และ path โมเดล CT2 ที่ระบุไว้ไม่พบ; Descript session ยังติด 5-hour quota จึงยังไม่มี transcript ที่ตรวจเทียบกับเสียงได้ |

## การตัดสินใจที่ยังค้าง

- ให้เจ้าของเครื่องตัดสินใจว่าจะรอ marketplace ของ superpowers หรือเปลี่ยนแหล่งติดตั้ง 7.1.0 หลังตรวจ branch behavior
- ให้เจ้าของเครื่องตัดสินใจว่าจะรัน `rea setup` และจัดการสำเนา Hyperframes เก่าใน OpenCode หรือไม่
- หลัง Claude Code quota ใช้งานได้ ให้ทดสอบ Descript `list_projects` และ discovery ใน session ก่อนพิจารณาย้ายโฟลเดอร์
- งานทดสอบ ASR/QC ต้องใช้ audio sample ที่ได้รับอนุญาตและมีโมเดล Whisper ที่ repo ระบุไว้; อย่าสร้างผล QC จากการเดา

การเปลี่ยน config นอก repo ในช่วงตรวจนี้ไม่ได้ force-update หรือลบสำเนาใด ๆ และไม่มี API key ถูกบันทึกในไฟล์