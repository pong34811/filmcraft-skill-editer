# Third-party skills: install and compatibility

ตรวจสอบเมื่อ 2026-12-29 ทั้ง 9 รายการและ `ffmpeg-skill` มาพร้อม repo แล้ว เวอร์ชันและสถานะ upstream เป็น snapshot ณ วันที่ตรวจ ขั้นตอนบนเครื่องใหม่อยู่ใน [README.md](../README.md)

## Scope: repo

| รายการ | รุ่นที่ล็อกใน repo | License | อยู่ที่ไหน | Claude Code | Codex | OpenCode | Antigravity CLI |
|---|---|---|---|---|---|---|---|
| whisper | 1.1.0, `7e76370` | Apache-2.0 | `third_party/whisper/` | ได้ | ได้ | ได้ | ได้ |
| Descript Skills | `5f12371` | MIT | `third_party/descript-skills/` | ได้ 3 skill | ได้ 3 skill | ได้ 3 skill | ได้ 3 skill |
| hyperframes | v0.10.81, `c2ec3b8` | Apache-2.0 | `third_party/hyperframes/` | ได้ 10 skill | ได้ 10 skill | ได้ 10 skill | ได้ 9 skill |
| superpowers | tag `v7.1.0` | MIT | config ของแต่ละโปรแกรม | ได้หลังติดตั้ง | ได้ 15 skill | ได้ 15 skill พร้อม bootstrap | จาก `~/.gemini/config/plugins/superpowers/` (v7.1.0) |
| ponytail | tag `v5.4.0` | MIT | config ของแต่ละโปรแกรม | ได้หลังติดตั้ง | ได้ 7 skill; hooks ใช้ได้หลัง trust | ได้ 7 skill พร้อมคำสั่ง `/ponytail` | จาก `~/.gemini/config/skills/ponytail*` (v5.4.0, 7 skill) |
| uv / astral | commit `5909ea5` | MIT หรือ Apache-2.0 | config ของ Claude Code/Codex; `third_party/astral/` สำหรับ OpenCode และ Antigravity CLI | ได้หลังติดตั้ง | ได้ 3 skill | ได้ 3 skill | ได้ 3 skill (ผ่าน `.agents/skills.json`) |
| caveman | tag `v5.1.0` | Apache-2.0 | config ของ Claude Code/Codex; `third_party/caveman/` สำหรับ OpenCode และ Antigravity CLI | ได้หลังติดตั้ง; ไม่มี dependencies ของ pnpm | ได้ 22 skill | ได้ 22 skill | ได้ 22 skill (ผ่าน `.agents/skills.json`) |
| context7 | npm 4.9.20 | MIT | config ของแต่ละโปรแกรม | เชื่อมต่อได้ | เชื่อมต่อได้ | เชื่อมต่อได้ | เชื่อมต่อได้ (ผ่าน `.agents/plugins/filmcraft-mcp/mcp_config.json`) |
| rea | npm 7.2.0 | MIT | config ของแต่ละโปรแกรม | เชื่อมต่อได้ (288 tools) | เชื่อมต่อได้ | เชื่อมต่อได้ | เชื่อมต่อได้ (ผ่าน `.agents/plugins/filmcraft-mcp/mcp_config.json`) |

- ผลนี้มาจาก clone ใหม่บน Windows: Claude Code 2.1.358 ใช้ config เปล่าที่ยังไม่ login จึงยืนยันได้ว่าโหลด skill, plugin และ MCP แต่ยังไม่ได้สั่งงานจริง; Codex 0.180.0 และ OpenCode 2.6.7 ยังเห็น skill ระดับผู้ใช้ของเครื่องนี้ด้วย จึงนับเฉพาะที่อยู่ใน clone
- config ของแต่ละโปรแกรม: Claude Code ใช้ `.claude/settings.json` กับ `.mcp.json`; Codex ใช้ `.codex/config.toml` ซึ่งชี้ไป `.agents/plugins/marketplace.json`; OpenCode ใช้ `opencode.json`; Antigravity CLI ใช้ `.agents/skills.json` และ `.agents/plugins/filmcraft-mcp/mcp_config.json` (ซึ่ง Codex ไม่โหลด เพราะไม่ได้อยู่ใน `.agents/plugins/marketplace.json`)
- skill ที่เป็นไฟล์และ agent ทั้งสามเห็นมี 26 ตัว: โปรเจกต์ 12, `ffmpeg-skill`, whisper, Descript 3 และ hyperframes 10 (`ramdy-creator-bootcamp` ไม่มี `SKILL.md`)
- Claude Code ต้องติดตั้ง plugin เองหนึ่งครั้งต่อ clone ตาม [เอกสาร Claude Code](https://code.claude.com/docs/en/plugins/loading#enabled-in-project-settings-but-not-installed)
- `enabledMcpjsonServers` อนุมัติ MCP 2 ตัวไว้ล่วงหน้า; มีผลหลังผู้ใช้ trust โฟลเดอร์เท่านั้น
- เครื่องที่มีของเดิมใน user config ใช้ต่อได้: ทดสอบกับ ponytail แล้ว marketplace และ plugin ระดับผู้ใช้ไม่เปลี่ยน ส่วน skill ชื่อซ้ำใน Codex จะแสดงสองรายการ และใน OpenCode สำเนาใน `~/.agents/skills` จะถูกใช้แทนตัวจาก plugin (เครื่องนี้มี superpowers 5 ตัวและ `ponytail`)

### สิ่งที่ต่างจาก Claude Code

| รายการ | Codex | OpenCode |
|---|---|---|
| superpowers | ไม่มี SessionStart hook ที่โหลด `using-superpowers` ให้ เพราะ upstream ไม่ส่ง hook มากับ plugin ของ Codex; Codex เลือก skill จาก description เอง | ไม่ขาด: plugin ใส่ bootstrap ให้ทุก request |
| ponytail | hooks 3 จุดทำงานหลัง trust ใน `/hooks`; ไม่มี task board และ hook ตรวจ tool call | plugin ใส่กฎให้ทุก request; ไม่มี task board และ hook ตรวจ tool call |
| astral | ไม่มี LSP `ty` | ไม่มี LSP `ty` จาก plugin |
| caveman | ไม่มี hooks, statusline และ subagent `cavecrew-*`; `/caveman-stats` ไม่มีข้อมูลจาก hook | เหมือน Codex และไม่มีคำสั่ง `/caveman` ที่จำโหมด |
| context7, rea | ไม่ขาด | ไม่ขาด |

- hook ของ caveman สำหรับ Codex และ plugin สำหรับ OpenCode มาจากตัวติดตั้งของ upstream ซึ่งเขียนลง user config จึงไม่ได้ใส่ใน repo
- marketplace ของ ponytail สำหรับ Codex ชี้ไป `main` repo นี้จึงมี `.agents/plugins/marketplace.json` ของตัวเองเพื่อล็อกรุ่น
- astral กับ caveman มีตัวชี้ใน `.opencode/skills` และ manifest `.agents/skills.json` เท่านั้น เพื่อไม่ให้ Claude Code และ Codex เห็นซ้ำกับ plugin
- Antigravity CLI โหลด MCP `context7` และ `rea` จาก `.agents/plugins/filmcraft-mcp/mcp_config.json` (ซึ่งเป็น native plugin ที่ไม่ได้อยู่ใน `marketplace.json` ของ Codex) ส่วน `superpowers` v7.1.0 และ `ponytail` v5.4.0 ยังติดตั้งใน `~/.gemini/config/` ของเครื่อง (สำรองของเดิมไว้ที่ `~/.claude/backups/thirdparty-20261229/gemini-before-update/`)

## Hermes

ตรวจเมื่อ 2026-12-29 บน Windows จาก run จริงของ Multica (โฟลเดอร์งานคือ root ของ repo) Hermes ไม่มีไฟล์ config ใน repo ค่าทั้งหมดอยู่ใน user config `%LOCALAPPDATA%\hermes\config.yaml`

| รายการ | รุ่น | Hermes อ่านจาก | ผลใน run ของ Multica |
|---|---|---|---|
| FilmCraft 12 ตัว, `ffmpeg-skill`, whisper, Descript 3, hyperframes 9 | ตาม repo | `.agents/skills/` หลัง `hermes skills trust` | เห็นครบ 26 ตัว |
| uv / astral 3, caveman 22 | `5909ea5`, v5.1.0 | `third_party/` ผ่าน `skills.external_dirs` | เห็นครบ 25 ตัว; ใช้ได้ทุกโฟลเดอร์ตราบใดที่เข้าถึง path ของ repo ได้ |
| superpowers | v7.1.0, `522986d` | `%LOCALAPPDATA%\hermes\plugins\superpowers` | เห็น 15 skill; bootstrap ใส่เฉพาะ turn แรกของ session ใหม่ จึงไม่มีใน session ที่เปิดก่อนติดตั้ง |
| ponytail | v5.4.0, `4b36f09` | `%LOCALAPPDATA%\hermes\plugins\ponytail` | เห็น 7 skill และกฎโหมด `full` ทำงาน |
| context7, rea | npm 4.9.20, 7.2.0 | `mcp_servers` | server เริ่มได้ แต่ **เรียกใช้ไม่ได้ใน session เดิม** ดูด้านล่าง |

- **MCP ใน session เดิม:** Hermes ล็อกรายการ toolset ของ session ที่ Multica เปิดไว้ตั้งแต่ตอนสร้าง MCP ที่เพิ่มทีหลังจึงไม่ขึ้น แม้ restart gateway แล้ว ต้องเริ่มงานใหม่ใน Multica (issue ใหม่) ยังไม่ได้ทดสอบว่า issue ใหม่เรียก MCP ได้; การเรียก `context7` ผ่าน `hermes chat` ใน repo ทำได้แล้ว
- **skill ชื่อซ้ำ:** ใน repo นี้ `ascii-video` ของ Descript ถูกใช้แทนตัวที่มากับ Hermes และ hyperframes จาก repo ถูกใช้แทนสำเนาในเครื่อง
- **caveman:** ใช้เมื่อเรียกเท่านั้น ไม่มี hook ที่เปิดโหมดเอง

### superpowers และ ponytail

ทั้งคู่ใส่กฎในทุก session ของ Hermes ไม่ใช่เฉพาะ repo นี้ และต้องข้ามการตรวจตอนติดตั้ง เจ้าของโปรเจกต์อนุมัติเมื่อ 2026-12-29 เฉพาะรุ่นด้านล่าง ถ้าเปลี่ยนรุ่นต้องตรวจและขออนุมัติใหม่ ห้ามปิดตัวสแกนทั้งระบบ (`plugins.scan_on_install`)

- **superpowers:** ตัวสแกนให้ผล CAUTION 183 รายการ (HIGH 7 จุด อยู่ในเอกสาร สคริปต์เทสต์ และคำสั่งตัวอย่างใน skill) และบล็อกไว้ จึงใช้ `--force` กับ commit นี้เท่านั้น
- **ponytail:** Hermes ไม่รับ `plugin.json` ของรุ่นนี้ จึง clone เองตาม `INSTALL.md` ของ upstream วิธีนี้ไม่ผ่านตัวสแกน; ก่อนเปิดใช้ได้อ่าน `__init__.py` และ `plugin.yaml` แล้ว ไม่พบการใช้ network, subprocess หรือ credential

```powershell
# สำรองก่อน
Copy-Item "$env:LOCALAPPDATA\hermes\config.yaml" "$env:LOCALAPPDATA\hermes\config.yaml.before-plugins"

hermes plugins install obra/superpowers --ref 522986dabe61efd8bee711a6ffe30df679cf6195 --force --no-enable
hermes plugins enable superpowers

git clone --branch v5.4.0 --depth 1 https://github.com/DietrichGebert/ponytail.git "$env:LOCALAPPDATA\hermes\plugins\ponytail"
git -C "$env:LOCALAPPDATA\hermes\plugins\ponytail" rev-parse HEAD   # ต้องได้ 4b36f09c2754e7663f93afe1ee8b79b684e59356
hermes plugins enable ponytail

hermes gateway restart   # ตัดงาน Hermes ที่กำลังรัน
```

ถอนออก:

```powershell
hermes plugins disable superpowers
hermes plugins remove superpowers
hermes plugins disable ponytail
Remove-Item -Recurse -Force "$env:LOCALAPPDATA\hermes\plugins\ponytail"
hermes gateway restart
```

คำสั่งตั้งค่า ติดตั้ง และถอน (ยกเว้น restart) ทดสอบแล้วใน Hermes home เปล่าบนเครื่องนี้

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
| pytest | 91 tests ผ่านเมื่อจำกัดการเก็บ test ไว้ที่ไฟล์ของ repo |
| check_versions | ผ่าน: skill frontmatter, ตาราง และ release version ตรงกัน |
| Thai audio transcription + subtitle QC | lead เลื่อนไปทำกับคลิปตัดต่อจริงชิ้นถัดไป; รอบตรวจนี้ไม่ได้สร้าง transcript ตัวอย่าง จึงไม่ระบุว่าผ่านการตรวจความแม่นยำเสียง |

## สถานะหลังการตัดสินใจของ lead

- เปิดใช้ superpowers 7.1.0 จาก `superpowers-dev`; กฎทำงานบน `main` เท่านั้นใน `AGENTS.md` ยังคงมีผล
- ตั้งค่าและตรวจ junction ของ Hyperframes กับ Descript แล้ว; คง `rea-agents` 7.2.0 โดยไม่ติดตั้ง frida/dynamic engine
- lead เลื่อน ASR/QC ด้วยเสียงจริงไปยังคลิปจริงชิ้นถัดไป; สถานะในรายงานนี้ยังไม่ระบุว่าผ่าน

สำรองการเปลี่ยนแปลง user-level configuration ไว้ที่ `~/.claude/backups/thirdparty-20261229/` ก่อนแก้ไข; repo นี้ไม่มีการบันทึก API key
