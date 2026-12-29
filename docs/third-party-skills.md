# Third-party skills: install and compatibility

ตรวจสอบเมื่อ 2026-12-29 ทั้ง 9 รายการและ `ffmpeg-skill` มาพร้อม repo แล้ว เวอร์ชันและสถานะ upstream เป็น snapshot ณ วันที่ตรวจ ขั้นตอนบนเครื่องใหม่อยู่ใน [README.md](../README.md)

## Scope: repo

| รายการ | รุ่นที่ล็อกใน repo | License | อยู่ที่ไหน | Claude Code | Codex | OpenCode |
|---|---|---|---|---|---|---|
| whisper | 1.1.0, `7e76370` | Apache-2.0 | `third_party/whisper/` | ได้ | ได้ | ได้ |
| Descript Skills | `5f12371` | MIT | `third_party/descript-skills/` | ได้ 3 skill | ได้ 3 skill | ได้ 3 skill |
| hyperframes | v0.10.81, `c2ec3b8` | Apache-2.0 | `third_party/hyperframes/` | ได้ 10 skill | ได้ 10 skill | ได้ 10 skill |
| superpowers | tag `v7.1.0` | MIT | `.claude/settings.json` | ได้หลังติดตั้ง | ไม่ได้จาก repo นี้ | ไม่ได้จาก repo นี้ |
| ponytail | tag `v5.4.0` | MIT | `.claude/settings.json` | ได้หลังติดตั้ง | ไม่ได้จาก repo นี้ | ไม่ได้จาก repo นี้ |
| uv / astral | commit `5909ea5` | MIT หรือ Apache-2.0 | `.claude/settings.json` | ได้หลังติดตั้ง | ไม่ได้จาก repo นี้ | ไม่ได้จาก repo นี้ |
| caveman | tag `v5.1.0` | Apache-2.0 | `.claude/settings.json` | ได้หลังติดตั้ง; ไม่มี dependencies ของ pnpm | ไม่ได้จาก repo นี้ | ไม่ได้จาก repo นี้ |
| context7 | npm 4.9.20 | MIT | `.mcp.json` | เชื่อมต่อได้ | ไม่ได้จาก repo นี้ | ไม่ได้จาก repo นี้ |
| rea | npm 7.2.0 | MIT | `.mcp.json` | เชื่อมต่อได้ (288 tools) | ไม่ได้จาก repo นี้ | ไม่ได้จาก repo นี้ |

- ผลนี้มาจาก clone ใหม่บน Windows: Claude Code 2.1.358 ใช้ config เปล่าที่ยังไม่ login จึงยืนยันได้ว่าโหลด skill, plugin และ MCP แต่ยังไม่ได้สั่งงานจริง; Codex 0.180.0 และ OpenCode 2.6.7 ยังเห็น skill ระดับผู้ใช้ของเครื่องนี้ด้วย จึงนับเฉพาะที่อยู่ใน clone
- skill ใน repo ที่ agent ทั้งสามเห็นมี 26 ตัว: โปรเจกต์ 12, `ffmpeg-skill`, whisper, Descript 3 และ hyperframes 10 (`ramdy-creator-bootcamp` ไม่มี `SKILL.md`)
- plugin ต้องติดตั้งเองหนึ่งครั้งต่อ clone ตาม [เอกสาร Claude Code](https://code.claude.com/docs/en/plugins/loading#enabled-in-project-settings-but-not-installed)
- `enabledMcpjsonServers` อนุมัติ MCP 2 ตัวไว้ล่วงหน้า; มีผลหลังผู้ใช้ trust โฟลเดอร์เท่านั้น
- เครื่องที่มีของเดิมใน user config ใช้ต่อได้: ทดสอบกับ ponytail แล้ว marketplace และ plugin ระดับผู้ใช้ไม่เปลี่ยน ส่วน skill ชื่อซ้ำใน Codex จะแสดงสองรายการ

## ที่ติดตั้งใน user config ของเครื่องเดิม

ตารางนี้คือสิ่งที่มีอยู่แล้วในเครื่องที่ตรวจ ไม่ใช่ขั้นตอนติดตั้ง

| รายการ / upstream | วิธีติดตั้งและ scope | ติดตั้งอยู่ | upstream ล่าสุดที่ตรวจ | ความเข้ากันได้ |
|---|---|---|---|---|
| [whisper](https://github.com/TerminalSkills/skills) | คัดลอกเฉพาะ `skills/whisper/SKILL.md` ไป `~/.agents/skills/whisper/`; junction ที่ `~/.claude/skills/whisper` | 1.1.0; upstream HEAD `7e76370`; SHA-256 `764076B5FD7523E4EE81CBD9CE85012D74132918C8073640C5787A579FBF1633` | 1.1.0 / HEAD | ใช้เป็นเอกสารอ้างอิงเท่านั้น; pipeline ซับไทยยังใช้ Descript ก่อน แล้วจึงใช้ faster-whisper ผ่าน `uv` เมื่อ Descript ใช้ไม่ได้ |
| [Descript Skills](https://github.com/descriptinc/skills) | clone ไป `~/.claude/commands/descript-skills`; junction `~/.claude/skills/descript-skills` ชี้มายังโฟลเดอร์นี้ | HEAD `5f12371`; ไม่มี release | HEAD ตรงกัน | references ครบ; harness discover พบ `ascii-video`, `blog-post-social-video` และ `podcast-edit`; เนื้อหา Ramdy ไม่มี `SKILL.md` จึงไม่นับเป็น sub-skill |
| [superpowers](https://github.com/obra/superpowers) | Claude plugin `superpowers@superpowers-dev`; ถอนตัวติดตั้งเก่าจาก `claude-plugins-official` แล้ว | 7.1.0; `522986d` | v7.1.0 / HEAD | เปิดใช้อยู่และเป็นรุ่นล่าสุด; กฎทำงานบน `main` เท่านั้นใน `AGENTS.md` มีผลเหนือพฤติกรรมสร้าง branch อัตโนมัติ |
| [ponytail](https://github.com/DietrichGebert/ponytail) | Claude plugin จาก marketplace `ponytail` | 5.4.0; `c018488` | v5.4.0 / HEAD | ติดตั้งได้; มี hooks ตลอด session และ hook `tool.check` ตรวจสอบไม่ได้ครบ จึงอาจอนุมัติหรือเขียน tool call ใหม่ |
| [uv / ruff / ty](https://github.com/astral-sh/agent-plugins) | Claude plugin `astral` จาก marketplace | 0.1.0; `5909ea5` | HEAD ตรงกัน; ไม่มี release | เข้ากับ Python + uv ของ repo; LSP `ty` ไม่เพิ่ม context model |
| [hyperframes](https://github.com/heygen-com/hyperframes) | ติดตั้งด้วย `npx skills`; junction ของ OpenCode ชี้ไป `~/.agents/skills/` | v0.10.81; CLI 0.10.81 | v0.10.81 (2026-12-29) | รายการ Hyperframes ทั้ง 9 รายการและ `figma`, `media-use`, `remotion-to-hyperframes`, `slideshow` เป็น junction ไปยัง shared store; ใช้ทำกราฟิกเท่านั้น ไม่ใช้แทน FilmCraft สำหรับงานตัดต่อหลัก |
| [context7](https://github.com/upstash/context7) | Claude user MCP; ตั้งเป็น `@latest`; ไม่ใส่ API key | npm 4.9.20 | 4.9.20 | ลงทะเบียน user MCP แล้ว; `claude mcp list` แสดง local server ว่า Not checked เพราะ workspace trust จึงยังไม่ยืนยัน tool call; `@latest` เปลี่ยนรุ่นได้ และ anonymous quota อาจมีข้อจำกัด |
| [rea](https://github.com/morluto/rea) | global npm package; คงค่า MCP user เดิมไว้ | `rea-agents` 7.2.0 (จาก 6.7.0) | 7.2.0 | ไม่รัน `rea setup` และไม่ติดตั้ง `frida`/dynamic engine เพราะโปรเจกต์ไม่ต้องใช้ engine นี้ |
| [caveman](https://github.com/JuliusBrussee/caveman) | Claude plugin จาก marketplace `caveman` | 5.1.0; `95227c7` | v5.1.0 / HEAD | ติดตั้งแล้ว แต่ plugin แจ้งว่าไม่ติดตั้ง yarn/pnpm dependencies จึงอาจมีบางส่วนใช้ไม่ได้ |

## ffmpeg-skill (ไฟล์ใน `skills/`)

| upstream | วิธีติดตั้งและ scope | เวอร์ชัน | ตรวจเมื่อ | ความเข้ากันได้ |
|---|---|---|---|---|
| [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | คัดลอก `SKILL.md` ไว้ใน `skills/ffmpeg-skill/`; โปรแกรมเรียกผ่าน `npx -y ffmpeg-skill@5.5.2` | 4.40.17 → 5.5.2; `460e629` | 2026-12-29 | ไม่มี skill อื่นใน repo เรียกสคริปต์เดิม; ทดสอบกับคลิปจำลองบน Windows แล้ว; ไม่มี hooks และไม่ได้ลงทะเบียน MCP |

รุ่น 5 เปลี่ยนจากสคริปต์ Python เป็นโปรแกรม Rust; breaking changes และ local patches ที่เลิกใช้อยู่ใน [VENDORED.md](../skills/ffmpeg-skill/VENDORED.md)

## Always-on และผลต่อ context

ข้อมูลจาก `claude plugin details` ณ วันตรวจ เป็นค่าประมาณของ harness ต่อ Claude Code session:

| Plugin | ประมาณ tokens/session | Hooks / ผลที่ควรรู้ |
|---|---:|---|
| caveman 5.1.0 | 1,991 | hooks 4 จุด; inject โหมดตอบสั้นทุก session |
| superpowers 7.1.0 | 848 | มี SessionStart hook; ตามข้อมูล plugin hook นี้ไม่เพิ่ม model context cost |
| ponytail 5.4.0 | 833 | hooks 3 จุด; มี hook ที่อาจ rewrite หรือ approve tool call |
| astral 0.1.0 | 154 | ไม่มี hooks; รวมประมาณ 3,826 tokens สำหรับ plugins ที่ระบุ |

ยอดนี้ไม่รวม skill descriptions ที่ registry โหลดไว้และ MCP tool schemas เมื่อเชื่อมต่อ

## Breaking changes และข้อควรระวัง

- **superpowers 7.1.0:** ติดตั้งจาก `superpowers-dev` ที่ commit `522986d`; อาจสร้าง branch เมื่อเริ่ม plan จาก `main` แต่ `AGENTS.md` เป็นกฎหลักของ repo ให้ทำงานบน `main` เท่านั้นและไม่สร้าง branch หรือ PR
- **rea 6.7.0 → 7.2.0:** ผล MCP ขนาดใหญ่ใช้ summary และ paging; error เพิ่ม `retry_class`; ข้ามสคริปต์ติดตั้ง frida เพราะโปรเจกต์นี้ไม่ใช้ frida จึงยังไม่รัน `rea setup`
- **hyperframes:** รุ่นจาก skills.sh อาจตามหลัง main หรือไม่ตรงกับ CLI; รายการ OpenCode ที่เกี่ยวข้องทั้ง 13 รายการชี้ด้วย junction ไปยัง skill store กลาง โดยไม่ได้เปลี่ยน skill อื่น
- **ponytail / caveman:** ตรวจ hooks และ dependency warning ก่อนใช้งาน; ทั้งคู่เปลี่ยนพฤติกรรม session แม้ไม่ได้เรียก skill โดยตรง
- **context7:** repo ล็อก 4.9.20; ของเดิมใน user config ยังเป็น `@latest`; ใช้ env var `CONTEXT7_API_KEY` สำหรับ key เท่านั้น
- **whisper:** skill ทั่วไปไม่แทน `filmcraft-thai-subtitles`; ห้ามข้าม Descript-first, Whisper fallback, proofread, resegment และ lint ของโปรเจกต์

## Compatibility checks

| การตรวจ | ผล |
|---|---|
| Descript folder | junction `~/.claude/skills/descript-skills` → `~/.claude/commands/descript-skills`; มี `references/descript-api.md` ครบ; harness discover พบ `ascii-video`, `blog-post-social-video` และ `podcast-edit`; ยังไม่ได้เปิด Claude Code session ใหม่หลังติดข้อจำกัด quota ก่อนหน้า |
| Descript MCP | `claude mcp list` แสดงว่า server connected; การ probe `list_projects` ก่อนหน้าหยุดเพราะ Claude ติดข้อจำกัด 5 ชั่วโมง; lead เลื่อน ASR/QC ด้วยเสียงจริงไปยังคลิปถัดไป จึงยังไม่สรุปความแม่นยำ transcript |
| OpenCode junctions | ตรวจแล้ว 13 junction ชี้ไป `~/.agents/skills/` และทุกโฟลเดอร์มี `SKILL.md`: Hyperframes 9 รายการ พร้อม `figma`, `media-use`, `remotion-to-hyperframes` และ `slideshow` |
| Ruff | ผ่านหลัง sync กลุ่ม dev ไปยัง virtualenv บน SSD |
| pytest | 86 tests ผ่านเมื่อจำกัดการเก็บ test ไว้ที่ไฟล์ของ repo |
| check_versions | ผ่าน: skill frontmatter, ตาราง และ release version ตรงกัน |
| Thai audio transcription + subtitle QC | lead เลื่อนไปทำกับคลิปตัดต่อจริงชิ้นถัดไป; รอบตรวจนี้ไม่ได้สร้าง transcript ตัวอย่าง จึงไม่ระบุว่าผ่านการตรวจความแม่นยำเสียง |

## สถานะหลังการตัดสินใจของ lead

- เปิดใช้ superpowers 7.1.0 จาก `superpowers-dev`; กฎทำงานบน `main` เท่านั้นใน `AGENTS.md` ยังคงมีผล
- ตั้งค่าและตรวจ junction ของ Hyperframes กับ Descript แล้ว; คง `rea-agents` 7.2.0 โดยไม่ติดตั้ง frida/dynamic engine
- lead เลื่อน ASR/QC ด้วยเสียงจริงไปยังคลิปจริงชิ้นถัดไป; สถานะในรายงานนี้ยังไม่ระบุว่าผ่าน

สำรองการเปลี่ยนแปลง user-level configuration ไว้ที่ `~/.claude/backups/thirdparty-20261229/` ก่อนแก้ไข; repo นี้ไม่มีการบันทึก API key
