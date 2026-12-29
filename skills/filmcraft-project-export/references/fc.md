# Installed stage commands

From the repository root use PowerShell with absolute job paths. Replace the
example folder and clip ID. Never invoke bare fc on Windows (Format-Custom
alias and system fc.exe). Run sync once, including ASR and align only if needed.
Plain `uv sync --locked` removes the ASR and align packages from an environment
that has them. Name every group you use, or add `--inexact` to keep the rest.
Keep existing overwrite, backup, live editing, caption and QC rules.

```powershell
Set-Location "Z:/github/filmcraft-skill-editer"
$env:UV_PROJECT_ENVIRONMENT = "$HOME/tools/venvs/filmcraft-skill-editer"
uv sync --locked --group asr --group align
$job = "D:/footage/job"
$env:SUBFIX_DIR = "$job/subs/subfix"
uv run --no-sync fc --job $job asr --dir $env:SUBFIX_DIR clip01
uv run --no-sync fc --job $job align clip01
uv run --no-sync fc --job $job export --project "$job/job.fcproj" --manifest "$job/scripts/manifest.json" --jobs 2
$files = (Get-ChildItem "$job/export/*.mp4").FullName
uv run --no-sync fc --job $job qc @files --strip-dir "$job/_qc"
uv run --no-sync fc --job $job copy "$job/staging" "$job/export"
```

Run stages independently. Copy is for verified staging transfers. For ASR
follow the Descript-first policy before using the local fallback, and review
the transcript before alignment. Align accepts clip IDs only. Each other
stage takes the original script flags. Direct scripts still work.
Export skips unchanged sequences when headless. See [--jobs and --force](export-jobs.md).
Omit --job to skip timing. With it, the existing timer appends to
`_qc/timing.jsonl` under an existing job folder. Avoid nesting timers.

Verify stdout with ConvertFrom-Json and compare exit_code to $LASTEXITCODE.
0 means child success, 1 means job/check failure, 2 means usage or missing
prerequisites. child_exit_code is null when no script ran. Runtime failures
after preflight follow the script status. All child output goes to stderr,
including child --json reports. Verify actual outputs before handoff.
