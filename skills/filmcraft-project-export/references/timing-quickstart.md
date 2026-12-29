## Measure pipeline stages

For timed runs, prefix each existing command with the wrapper below, using the footage folder as $job. Use the matching stage name (asr, align, export, qc, copy). Direct calls remain unchanged.

```powershell
$timer = "Z:/github/filmcraft-skill-editer/skills/filmcraft-project-export/scripts/time_stage.py"
uv run --no-sync python $timer --job $job export -- python "Z:/github/filmcraft-skill-editer/skills/filmcraft-project-export/scripts/filmcraft_export_all.py" --project $project --manifest $manifest
Get-Content "$job/_qc/timing.jsonl" -Tail 1 | ConvertFrom-Json
```

Verify stage, UTC start, elapsed seconds and exit code against actual outputs. Exclude failed, skipped and dry runs. Pass `--force` to filmcraft_export_all.py when timing an export, or unchanged sequences are skipped. See [baseline commands](timing.md).
