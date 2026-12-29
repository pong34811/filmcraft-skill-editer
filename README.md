# filmcraft-skill-editer

ชุด skill สำหรับ AI agent ที่ตัดต่อวิดีโอด้วย **FilmCraft** ใช้กับคลิปแนวนอน 16:9 และแนวตั้ง 9:16 ของช่อง VTuber และเกมภาษาไทย เช่น Katy404

แต่ละ skill บอก agent ว่าต้องรันคำสั่งอะไร (`filmcraft-cli`, สคริปต์ Python, Descript MCP) และต้องตรวจผลอย่างไร (`inspect`, `probe` หรือ render เฟรมจริง) ก่อนรายงานว่างานเสร็จ

## Skill ทั้งหมด

### Skill โปรเจกต์ (12 ตัว)

ทีมนี้เขียนและดูแลเอง โดย `filmcraft-workflow-edit` และ `filmcraft-render-video` มีบางส่วนดัดแปลงจาก [kanishk-gangwar/filmcraft-mcp](https://github.com/kanishk-gangwar/filmcraft-mcp) (MIT)

| Skill | เวอร์ชัน | ใช้ทำอะไร |
|---|---|---|
| [`filmcraft-project`](skills/filmcraft-project/SKILL.md) | 0.0.3 | เริ่มงานใหม่: สร้าง `.fcproj` นำเข้าคลิป สร้าง Timeline |
| [`youtube-downloader`](skills/youtube-downloader/SKILL.md) | 0.0.4 | โหลดคลิป/เพลย์ลิสต์ YouTube ลงโฟลเดอร์ฟุตเทจ คัดลอกพร้อมคำนวณ BLAKE3 แล้วอ่านกลับมาตรวจ |
| [`filmcraft-stream-highlights`](skills/filmcraft-stream-highlights/SKILL.md) | 0.3.4 | หาไฮไลต์ 30 วิ–3 นาทีจากไลฟ์ YouTube/ไลฟ์ยาว แล้วสร้าง Timeline ต่อคลิป; คะแนนไวรัล 0–100 + สัญญาณแชต/"clip that" แบบ StreamLadder; โปรไฟล์เกม/หัวข้อใน `references/topics/` + บังคับเก็บ `.fcproj` ในโฟลเดอร์ที่สั่งงาน |
| [`filmcraft-square`](skills/filmcraft-square/SKILL.md) | 0.3.2 | Timeline 16:9 / 9:16, ซูม VTuber, เลย์เอาต์แนวตั้ง 2 ชั้น |
| [`filmcraft-workflow-edit`](skills/filmcraft-workflow-edit/SKILL.md) | 0.2.2 | ตัดคลิปให้น่าดู: ฮุค ซูม ทรานซิชัน BGM |
| [`filmcraft-thai-subtitles`](skills/filmcraft-thai-subtitles/SKILL.md) | 0.2.2 | ซับไทยจาก Descript MCP → SRT → แทร็ก `TH Subs`; ถ้าใช้ Descript ไม่ได้ ถอดในเครื่องด้วย 2 โมเดลและเก็บผลไว้ใช้ซ้ำ; จับเวลาด้วย forced alignment + listen list |
| [`filmcraft-overlay-cards`](skills/filmcraft-overlay-cards/SKILL.md) | 0.0.2 | การ์ดภาพประกอบตรงคำพูด ทั้ง 16:9 และ 9:16 |
| [`filmcraft-render-video`](skills/filmcraft-render-video/SKILL.md) | 0.0.6 | export MP4 และตรวจไฟล์ก่อนส่งมอบ |
| [`filmcraft-project-export`](skills/filmcraft-project-export/SKILL.md) | 0.8.1 | งานชุดหลายคลิปในโปรเจกต์เดียว ตั้งแต่สร้างจนปิดงาน; export ซ้ำเฉพาะตัวที่เปลี่ยน และทำพร้อมกันได้ด้วย `--jobs` |
| [`filmcraft-clip-covers`](skills/filmcraft-clip-covers/SKILL.md) | 0.1.0 | ปกคลิป 16:9 + 9:16 ต่อคลิป: ตัวละครจากภาพอ้างอิง ข้อความจากเนื้อหาจริง พื้นหลังจากเฟรมของคลิป ตัดชื่อแชต/QR/ข้อมูลส่วนตัว เก็บข้างไฟล์คลิป; เลือกสไตล์ `classic` หรือ `label` |
| [`katy404-series-workflow`](skills/katy404-series-workflow/SKILL.md) | 0.3.2 | ซีรีส์ Katy404 รายวัน: มาตรฐาน Day 46 และสไตล์ Day 47–48; แนวตั้ง 2 ชั้น (`two_pane`) และบันทึก Day 54 |
| [`filmcraft-mcp-setup`](skills/filmcraft-mcp-setup/SKILL.md) | 0.0.2 | ตั้งค่า FilmCraft MCP server และ control port |

### Skill third-party (ใน repo 10 รายการ และแนวคิดอ้างอิง 1 รายการ)

ทั้ง 10 รายการมาพร้อม repo ใน 3 แบบ: **ไฟล์** (คัดลอกไว้ใน repo), **plugin** และ **MCP**. Claude Code อ่านจาก [`.claude/settings.json`](.claude/settings.json) กับ [`.mcp.json`](.mcp.json), Codex จาก [`.codex/config.toml`](.codex/config.toml), OpenCode จาก [`opencode.json`](opencode.json) และ Antigravity CLI จาก [`.agents/skills.json`](.agents/skills.json) กับ [`.agents/plugins/filmcraft-mcp/mcp_config.json`](.agents/plugins/filmcraft-mcp/mcp_config.json) โดยล็อกรุ่นเดียวกัน. ที่มาและวิธีอัปเดตไฟล์อยู่ใน [`skills/ffmpeg-skill/VENDORED.md`](skills/ffmpeg-skill/VENDORED.md) และ [`third_party/VENDORED.md`](third_party/VENDORED.md). `llm-wiki` เป็นแนวคิดอ้างอิงสำหรับจัดโครงสร้าง `wiki/` ไม่ใช่ skill.

| Skill | เวอร์ชัน | Scope | ใช้ทำอะไร |
|---|---|---|---|
| [`ffmpeg-skill`](skills/ffmpeg-skill/SKILL.md) | 5.5.2 | repo (ไฟล์) | แก้และตรวจวิดีโอด้วย FFmpeg: probe, ตัด, ซับ, loudness และตรวจไฟล์ก่อนส่ง |
| [whisper](https://github.com/TerminalSkills/skills) | 1.1.0 | repo (ไฟล์) | เอกสารอ้างอิงเท่านั้น; ซับไทยยังใช้ Descript ก่อนและ faster-whisper เป็น fallback |
| [Descript Skills](https://github.com/descriptinc/skills) | `5f12371` | repo (ไฟล์) | คู่มือ Descript; มี references และ discover 3 sub-skills: `ascii-video`, `blog-post-social-video`, `podcast-edit` |
| [superpowers](https://github.com/obra/superpowers) | 7.1.0 | repo (plugin) | ช่วยวางแผนและพัฒนาซอฟต์แวร์; กฎ `main`-only ใน `AGENTS.md` มีผลเหนือการสร้าง branch อัตโนมัติ |
| [ponytail](https://github.com/DietrichGebert/ponytail) | 5.4.0 | repo (plugin) | มี hooks ตรวจ tool calls และอาจ rewrite หรือ approve คำสั่ง |
| [uv / astral](https://github.com/astral-sh/agent-plugins) | 0.1.0 | repo (plugin) | เครื่องมือและ workflow สำหรับ Python, Ruff และ ty |
| [hyperframes](https://github.com/heygen-com/hyperframes) | v0.10.81 | repo (ไฟล์) | ใช้ทำภาพและกราฟิก; มี 10 skill; ไม่รวมไฟล์เสียง Pixabay; ไม่ใช้แทน FilmCraft |
| [context7](https://github.com/upstash/context7) | 4.9.20 | repo (MCP) | MCP สำหรับค้นเอกสารเทคนิค; ใช้ได้โดยไม่มี API key |
| [rea](https://github.com/morluto/rea) | 7.2.0 | repo (MCP) | MCP สำหรับ reverse engineering; ไม่ติดตั้ง `frida` หรือ dynamic engine |
| [caveman](https://github.com/JuliusBrussee/caveman) | 5.1.0 | repo (plugin) | มี hooks 4 จุดและ inject โหมดตอบสั้น; plugin แจ้งว่าอาจไม่มี dependencies ของ yarn/pnpm |
| [llm-wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) | — | แนวคิดอ้างอิง | แนวคิดฐานความรู้ถาวรของ Karpathy ที่ใช้อ้างอิงกับ `wiki/` (ไม่ใช่ skill ใน `skills/`) |

### ติดตั้งบนเครื่องใหม่

ต้องมี Git, Node.js (22.23.4+, 24.22.1+ หรือ 26.12.1+) และต่อเน็ต

1. clone repo แล้วเปิด agent ที่ root ของ repo; skill ที่เป็นไฟล์ทั้งหมด (โปรเจกต์ 12 ตัว, `ffmpeg-skill`, whisper, Descript, hyperframes) ใช้ได้ทันทีใน Claude Code, Codex และ OpenCode
2. **Claude Code:** รัน `claude` แล้วกดยอมรับ trust dialog หนึ่งครั้ง จากนั้นปิดแล้วติดตั้ง plugin 4 ตัว (Claude Code ไม่ติดตั้ง plugin จาก settings ของ repo ให้เอง):

   ```powershell
   $env:CLAUDE_CODE_SYNC_PLUGIN_INSTALL = "1"; claude -p /usage; Remove-Item Env:CLAUDE_CODE_SYNC_PLUGIN_INSTALL
   "superpowers@superpowers-dev", "ponytail@ponytail", "astral@astral-sh", "caveman@caveman" | ForEach-Object { claude plugin install $_ --scope project }
   ```

3. **Codex:** รัน `codex` แล้วกด trust โฟลเดอร์ Codex จะติดตั้ง plugin 4 ตัวเองเบื้องหลัง รอราว 1 นาทีแล้วเปิด session ใหม่ จากนั้นเปิด `/hooks` ตรวจและ trust hooks ของ ponytail ถ้า plugin ยังไม่ขึ้น ให้รัน:

   ```powershell
   codex plugin marketplace upgrade
   "superpowers", "ponytail", "astral", "caveman" | ForEach-Object { codex plugin add "$_@filmcraft-skill-editer" }
   ```

4. **OpenCode:** รัน `opencode` ได้เลย ครั้งแรกจะดาวน์โหลด superpowers กับ ponytail เอง ส่วน astral กับ caveman เป็นไฟล์ใน repo
5. **Antigravity CLI:** skill ที่เป็นไฟล์ (`whisper`, `Descript`, `hyperframes`, `ffmpeg-skill`), `astral` กับ `caveman` (ผ่าน `.agents/skills.json`) และ MCP `context7` กับ `rea` (ผ่าน `.agents/plugins/filmcraft-mcp/mcp_config.json`) โหลดจาก repo ได้เลย ส่วน `superpowers` (v7.1.0) กับ `ponytail` (v5.4.0) ไม่มี plugin marketplace ใน repo จึงต้องติดตั้งไว้ใน `~/.gemini/config/plugins/` หรือ `~/.gemini/config/skills/` ของเครื่อง
6. MCP `context7` และ `rea` เริ่มเองทั้งสี่โปรแกรม (Claude Code และ Codex เริ่มหลัง trust); ครั้งแรกอาจ timeout ระหว่างดาวน์โหลด ให้เปิด session ใหม่ ถ้ามี API key ของ context7 ให้ตั้งเป็น environment variable `CONTEXT7_API_KEY`

7. **Hermes:** ไม่มี config ใน repo จึงต้องตั้งค่าใน user config ของเครื่องหนึ่งครั้ง รันที่ root ของ repo:

   ```powershell
   hermes skills trust .
   $repo = (Get-Location).Path.Replace('\', '/')
   hermes config set skills.external_dirs "['$repo/third_party/astral/skills', '$repo/third_party/caveman/skills']"
   "y" | hermes mcp add context7 -- npx -y "@upstash/context7-mcp@4.9.20"
   "y" | hermes mcp add rea -- npx -y rea-agents@7.2.0 mcp
   ```

   - `external_dirs` แทนที่ค่าเดิมทั้งรายการ ถ้ามีของเดิมให้ใส่รวมไปด้วย
   - ถ้า `rea` timeout ระหว่างดาวน์โหลดครั้งแรก ค่าจะถูกบันทึกแบบปิดไว้ ให้รัน `hermes mcp test rea` แล้ว `hermes mcp enable rea`
   - `superpowers` กับ `ponytail` เป็นตัวเลือก: ทั้งคู่ใส่กฎในทุก session ของ Hermes และต้องข้ามการตรวจตอนติดตั้ง อ่าน [เงื่อนไข คำสั่งติดตั้ง และวิธีถอน](docs/third-party-skills.md#hermes) ก่อน
   - เปิดงานหรือ session ใหม่หลังตั้งค่า เพราะ session เดิมที่มาจาก Multica จะไม่เห็น MCP ที่เพิ่มทีหลัง

Codex, OpenCode และ Antigravity CLI ได้ครบทั้ง 10 รายการ แต่ hooks บางส่วนมีเฉพาะใน Claude Code ดู [สิ่งที่ต่างกันในแต่ละโปรแกรม](docs/third-party-skills.md#สิ่งที่ต่างจาก-claude-code)

ดูรายละเอียดภาษาไทยของแต่ละ skill ได้ที่ [`wiki/index.md`](wiki/index.md)

## LLM Wiki และ third-party skills

`wiki/` คือฐานความรู้ถาวรของ repo; เริ่มอ่านที่ [`wiki/index.md`](wiki/index.md) เพื่อดู skill ของโปรเจกต์และแนวทางทำงาน. รายการ `llm-wiki` ด้านบนเป็นแนวคิดอ้างอิงสำหรับโครงสร้าง wiki ไม่ใช่ skill ที่ติดตั้งหรือโค้ดที่ vendored ใน repo.

ดู [`docs/third-party-skills.md`](docs/third-party-skills.md) สำหรับ scope, เวอร์ชัน/commit, always-on context, breaking changes และความเข้ากันได้. รายงานเป็น snapshot ตามวันที่ตรวจ ให้ตรวจ upstream ก่อนอัปเดต.

- Claude plugins ที่ทำงานตลอด session มี context ประมาณ 3,826 tokens/session สำหรับ caveman, superpowers, ponytail และ astral; ตัวเลขนี้ไม่รวม MCP tool schemas.
- `superpowers` ใช้รุ่น 7.1.0 จาก `superpowers@superpowers-dev`; แม้ plugin อาจสร้าง branch อัตโนมัติเมื่อเริ่ม plan จาก `main` ให้ยึด `AGENTS.md` ซึ่งกำหนดให้ repo นี้ทำงานบน `main` เท่านั้น.
- ใช้ Hyperframes เตรียมภาพหรือกราฟิกเพื่อนำเข้า FilmCraft ซึ่งยังเป็นโปรแกรมตัดต่อและ export หลัก.
- Descript Skills มี `references/` ครบ และให้ skill `ascii-video`, `blog-post-social-video`, `podcast-edit`.
- Whisper skill ทั่วไปเป็นเอกสารอ้างอิง; ซับไทยให้ใช้ Descript ก่อน แล้วใช้ faster-whisper เป็น fallback พร้อม proofread, resegment และ lint ตาม `filmcraft-thai-subtitles`.

## ถอดเสียงเป็นซับไทย

ขั้นตอนและกฎเต็มอยู่ที่ [`skills/filmcraft-thai-subtitles/SKILL.md`](skills/filmcraft-thai-subtitles/SKILL.md)

- **ลำดับเครื่องมือ:** ใช้ Descript MCP ก่อน (ไฟล์ในเครื่องใช้ `import_media`, URL ใช้ `transcribe_audio_video` เลือกอย่างเดียวต่อหนึ่งเสียง) → ถ้าใช้ไม่ได้เปลี่ยนทันทีเป็น `faster-whisper` 2 โมเดลบน GPU ในเครื่อง (`transcribe_two_engine.py`, เก็บ cache ตาม hash ใน `asr-cache/`) → ใช้ WhisperX บน CPU เป็นทางเลือกสุดท้ายเท่านั้น (ห้ามใช้ FilmCraft `sequence.transcribe`)
- **โมเดล Engine A/B:** Engine A เลือกตามลำดับ `--th-model` → `TH_WHISPER_CT2` → `medium` (ใช้โมเดลไทย `biodatlab/whisper-th-large-v3-combined` ได้เมื่อแปลงเป็น CT2 และตั้ง `TH_WHISPER_CT2`) ส่วน Engine B เลือกตาม `--b-model` → `WHISPER_MODEL_B` → `large-v3`
- **การจับเวลา:** หลังตรวจและรวมข้อความร่าง ให้จับเวลาคำ/วลีจากเสียงที่ตัดแล้วด้วย forced alignment (`build_srt_aligned.py`, โมเดล `airesearch/wav2vec2-large-xlsr-53-th`) ไม่หารเวลาตามจำนวนตัวอักษร
- **ตรวจกับเสียงจริง:** ข้อความจากทั้ง Descript และ Whisper เป็นฉบับร่าง ต้องตรวจชื่อคน ชื่อเกม และตัวเลขกับเสียงจริง และรัน `caption_lint.py --max-chars 14 --min-seconds 0.5` ก่อนนำเข้าแทร็ก `TH Subs`
- **คำสั่ง `fc`:**
  ```powershell
  uv run --no-sync fc --job "D:/footage/job" asr --dir "D:/footage/job/subs/subfix"
  $env:SUBFIX_DIR = "D:/footage/job/subs/subfix"
  uv run --no-sync fc --job "D:/footage/job" align
  ```

## มาตรฐานงาน

- **หนึ่งงาน = หนึ่ง `.fcproj`** มี Timeline คู่กันต่อคลิป:
  - `Main 16x9` 1920×1080, 60 fps, preset `YouTube 1080p Full HD`
  - `Short 9x16` 1080×1920, 60 fps, preset `YouTube Shorts 1080×1920`
  - ไม่ทำ 1:1 และไม่แยกโปรเจกต์แนวนอนกับแนวตั้ง
- **ซับไทย:** ใช้ Descript MCP ก่อน หากใช้งานไม่ได้ใช้ `faster-whisper` 2 โมเดลในเครื่อง (WhisperX บน CPU เป็นทางเลือกสุดท้าย) และตรวจกับเสียงจริงทุกครั้ง, แทร็ก `TH Subs` แทร็กเดียว, ฟอนต์ Mitr Bold 56, บรรทัดเดียวไม่เกิน 14 ตัวอักษร, `lineSpacing` 2.0 (ค่าเริ่มต้นของ FilmCraft ตัดวรรณยุกต์), ระยะจากขอบล่าง 0.1706 (16:9) และตำแหน่งซับที่รอยต่อ 9:16 (1056/864: bottom 0.4302/size 56/outline 6 ข้อความต่ำสุดประมาณ 37 px เหนือรอยต่อ ไม่ใช่กึ่งกลาง วางเหนือหน้า; 608/1312: top 0.2814/size 46/outline 8 กึ่งกลางรอยต่อ; 0.683 ถูกจำกัดเป็น 0.45; ถ้าทับให้ขยับ crop ชั้นล่างลง ไม่เปิดช่อง/ยืดภาพ)
- **แนวตั้ง 9:16:** มี 2 ชั้นเท่านั้น คือเกมด้านบน (สูง 1056 px) และ VTuber ด้านล่างเต็มความกว้าง 1080×864 ไม่มีพื้นหลัง blur
- **การ์ดภาพประกอบ:** วางกลางจอ กว้างราว 29% ของเฟรม และมี cross-dissolve 8 เฟรม
- **เสียง:** −14 LUFS, true peak ไม่เกิน −1 dBFS
- **วิธีทำงาน:** แก้สดในแอปผ่านพอร์ตควบคุม (`--control 9876` / `--bridge 127.0.0.1:9876`), สำรองไฟล์ก่อนแก้ทุกครั้ง, render เฟรมจริงตรวจทุกครั้งที่แก้, และ export ใหม่ทุกครั้งหลังแก้ซับ การ์ด หรือเลย์เอาต์

กฎทั้งหมดที่ agent ต้องทำตามอยู่ใน [`AGENTS.md`](AGENTS.md)

## ทีม

| Agent | หน้าที่ |
|---|---|
| claude | หัวหน้าทีม และตรวจงานรอบสุดท้าย |
| hermes | ตัดแนวนอน `Main 16x9` และวางการ์ดภาพประกอบ |
| antigravity | ตัดแนวตั้ง `Short 9x16` |
| chatgpt | ซับไทยจาก Descript เข้าทั้งสอง Timeline |
| opencode | สร้างโปรเจกต์ นำเข้าไฟล์ และ export |

ลำดับงานและกติกาทำงานร่วมกันอยู่ใน [`wiki/team-roles.md`](wiki/team-roles.md)

## โครงสร้าง repo

```
AGENTS.md          กฎสำหรับ agent ทุกตัว
skills/
  <skill-name>/
    SKILL.md       ขั้นตอน + วิธีตรวจผล (ภาษาอังกฤษ)
    references/    บันทึกยาว ตัวอย่างงานจริง
    scripts/       สคริปต์ Python / แม่แบบ .jsonl
    templates/     แม่แบบสรุปงาน แผนงาน
wiki/              ฐานความรู้ภาษาไทย (index, หน้า skill, หน้าที่ทีม)
third_party/       skill จากภายนอก: whisper, Descript, hyperframes, astral, caveman
.claude/ .agents/ .opencode/  ตัวชี้ให้ agent เจอ skill (สร้างด้วย link_skills.py)
.claude/settings.json .mcp.json  plugin และ MCP ของ Claude Code
.codex/config.toml .agents/plugins/  plugin และ MCP ของ Codex และ Antigravity CLI (.agents/plugins/filmcraft-mcp/)
.agents/skills.json  manifest ให้ Antigravity CLI โหลด astral/caveman โดยไม่ซ้ำกับ Codex
opencode.json      plugin และ MCP ของ OpenCode
docs/              รายงานสถานะ third-party skills
filmcraft_cli.py   คำสั่ง fc
scripts/           ตรวจเลขเวอร์ชัน (check_versions.py) และสร้างตัวชี้ skill (link_skills.py)
tests/             เทสต์ของ fc, การคัดลอก และเลขเวอร์ชัน
Releases/          บันทึกแต่ละเวอร์ชัน
.github/workflows/ ตรวจโค้ดอัตโนมัติทุก PR
```

## สิ่งที่ต้องมีในเครื่อง

- FilmCraft และ `filmcraft-cli.exe` v0.21.0 (`C:\Program Files\FilmCraft\`)
- ตัวแปร `FILMCRAFT_CONTROL_TOKEN` (ใช้ค่าเดียวกันทั้งแอปและ CLI) สำหรับแก้สดผ่าน control port
- Descript MCP (`https://api.descript.com/v2/mcp`) สำหรับถอดเสียงภาษาไทย
- Python 3.12+ และ [`uv`](https://docs.astral.sh/uv/) (ใช้ `pyproject.toml` + `uv.lock`) และ ffmpeg/ffprobe สำหรับสคริปต์ตรวจไฟล์
  - สคริปต์ stdlib (ส่วนใหญ่ใน repo): `uv run --no-sync python <script.py> ...` *(หมายเหตุ: `--no-sync` ไม่ติดตั้ง dependency ให้ ใช้เฉพาะสคริปต์ stdlib หรือเมื่อ `.venv` ติดตั้งกลุ่มที่ต้องใช้ไว้แล้วเท่านั้น)*
  - กลุ่มเสียง (`numpy`, `soundfile`, `pythainlp`): `uv run --group audio python <script.py> ...`
  - กลุ่มถอดเสียง (`faster-whisper` + CUDA DLLs บน Windows): `uv run --group asr python <script.py> ...`
  - กลุ่มบังคับจับเวลาซับไทย (`torch`/`torchaudio` cu128 บน Windows, `transformers`): `uv run --group align python <script.py> ...`
  - **หากเก็บ repo บนไดรฟ์เครือข่าย เช่น `Z:\`:** แนะนำตั้ง `UV_PROJECT_ENVIRONMENT` ชี้ไปยังโฟลเดอร์บน SSD `C:` ก่อนรัน `uv sync` / `uv run` (ทดสอบจริงกลุ่ม `asr+align`: ติดตั้ง `55.19 s` เทียบ `3,325.20 s` บน `Z:` เร็วขึ้น ~60× และ median `import torch, faster_whisper` `19.51 s` เทียบ `227.97 s` เร็วขึ้น ~11.7×):
    ```powershell
    $env:UV_PROJECT_ENVIRONMENT = "C:\Users\pc-server\tools\venvs\filmcraft-skill-editer"
    uv sync --frozen --group asr --group align
    ```

## ติดตั้งให้ agent

ทุก skill อยู่ที่ `skills/` ในโฟลเดอร์นี้ที่เดียว โฟลเดอร์ skill ของ agent (`.claude\skills`, `.agents\skills`) ต้องลิงก์มาที่นี่ด้วย directory junction ไม่ใช่คัดลอกไป ส่วน Hermes อ่านจาก repo โดยตรงตาม[ขั้นตอนเครื่องใหม่](#ติดตั้งบนเครื่องใหม่):

```powershell
New-Item -ItemType Junction -Path "<agent-skills-dir>\filmcraft-project-export" -Target "<repo>\skills\filmcraft-project-export"
```

## เพิ่มหรือแก้ skill

1. สร้างโฟลเดอร์ `skills/<ชื่อตัวเล็ก-ขีดกลาง>/SKILL.md` ตามรูปแบบใน `AGENTS.md` (frontmatter `name`, `description` ไม่เกิน 60 ตัวอักษร, `version`)
2. ต้องมีหัวข้อ **Verify** ที่บอกวิธีตรวจผลจริง
3. เพิ่ม `version` ทุกครั้งที่แก้
4. เพิ่มแถวหรือแก้เลขเวอร์ชันใน 4 ไฟล์: `README.md`, `skills/README.md`, `wiki/README.md` และ `wiki/index.md` (skill จากภายนอกให้อยู่ในตาราง third-party และมี `VENDORED.md`) แล้วเพิ่มหน้าใน `wiki/skills/`
5. รัน `uv run --no-sync python scripts/check_versions.py` ถ้าเลขไม่ตรงกันหรือตกหล่นไฟล์ใด CI จะไม่ผ่าน

## คำสั่ง fc

ที่ราก repo รัน `uv sync --locked --inexact` เพื่อติดตั้ง แล้วใช้ `uv run --no-sync fc --help` เพื่อหลีกเลี่ยงชื่อซ้ำกับ PowerShell และ Windows
สำหรับงานเสียงติดตั้งด้วย `uv sync --locked --group asr --group align` ดู[ตัวอย่าง 5 คำสั่ง](skills/filmcraft-project-export/references/fc.md)
**ระวัง:** `uv sync --locked` ที่ไม่ระบุ group และไม่ใส่ `--inexact` จะถอนแพ็กเกจ ASR/align ที่ติดตั้งไว้ใน environment เดิม
ใช้ `uv run --no-sync fc --job "D:/footage/job" qc "D:/footage/job/export/demo_16x9.mp4" --strip-dir "D:/footage/job/_qc"` เพื่อจับเวลาพร้อมตรวจไฟล์

- stdout มี JSON เดียว ส่วน log จากสคริปต์เดิมอยู่ที่ stderr
- `exit_code` 0 สำเร็จ, 1 งานหรือการตรวจไม่ผ่าน, 2 เรียกผิดหรือขาดเครื่องมือ
- รันซ้ำเร็วขึ้น: `asr` ใช้ผลเดิมเมื่อเสียงไม่เปลี่ยน ([รายละเอียด](skills/filmcraft-thai-subtitles/references/asr-cache.md)) และ `export` ข้าม sequence ที่ไม่เปลี่ยน ([รายละเอียด](skills/filmcraft-project-export/references/export-jobs.md)) ใส่ `--force` เมื่อต้องการทำใหม่ทั้งหมด
- `child_exit_code` เก็บรหัสเดิมของสคริปต์ลูก หรือ null เมื่อยังไม่ได้เรียกสคริปต์

## ตรวจโค้ดและเวอร์ชัน

ใช้ Python 3.12 และ uv ที่ราก repo โดยตั้ง `UV_PROJECT_ENVIRONMENT` เป็นพาธบน SSD หาก repo อยู่บนไดรฟ์เครือข่าย

```powershell
uv sync --locked --inexact
uv run --no-sync ruff check .
uv run --no-sync python -m pytest -q
uv run --no-sync python scripts/check_versions.py
```

## Release

| เวอร์ชัน | สรุป |
|---|---|
| [v0.16.0](Releases/v0.16.0.md) | แยก skill โปรเจกต์กับ third-party และสรุปทุกอย่างหลัง v0.10.1 |
| [v0.15.0](Releases/v0.15.0.md) | คัดลอกและคำนวณ BLAKE3 ไปพร้อมกัน แล้วอ่านปลายทางกลับมาตรวจ |
| [v0.14.0](Releases/v0.14.0.md) | export ซ้ำเฉพาะตัวที่เปลี่ยน และทำพร้อมกันได้ด้วย `--jobs` |
| [v0.13.0](Releases/v0.13.0.md) | เก็บผลถอดเสียงไว้ใช้ซ้ำ ไม่ต้องโหลดโมเดลเมื่อเสียงไม่เปลี่ยน |
| [v0.12.0](Releases/v0.12.0.md) | เพิ่มคำสั่ง `fc` สำหรับ 5 ขั้นตอน |
| [v0.11.1](Releases/v0.11.1.md) | แยกคู่มือเฉพาะงานออกจาก 3 skill เพื่อลดข้อความที่ต้องอ่านตอนเริ่มงาน |
| [v0.11.0](Releases/v0.11.0.md) | เพิ่ม CI และตรวจเลขเวอร์ชันของ skill กับโปรเจกต์ |
| [v0.10.2](Releases/v0.10.2.md) | เพิ่ม[ตัวจับเวลา 5 ขั้นตอน](skills/filmcraft-project-export/references/timing.md) |

v0.10.1 และรุ่นก่อนหน้าดูได้ที่ [GitHub Releases](https://github.com/pong34811/filmcraft-skill-editer/releases)
