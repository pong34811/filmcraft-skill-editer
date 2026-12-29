# Thai Whisper CT2 conversion

Complete this once before using the Thai model in [batch transcription](../SKILL.md#long-streams-and-batch-highlights).

   **Thai fine-tune setup (recommended, one-time, outside repo):** on a single test clip (Day 56, `60.821 s`, 190 Thai words), `biodatlab/whisper-th-large-v3-combined` (`Apache-2.0`) cut WER from `53.68%` (`medium`) / `36.84%` (`large-v3`) down to **`21.58%`** (CER `32.68%` → **`15.82%`**, peak VRAM `3840 MiB` on GTX 1650). Convert in an isolated venv and set `TH_WHISPER_CT2`:
   ```powershell
   # Run once in a separate conversion venv (outside repo, ~3 GB output)
   uv venv --python 3.12 "$env:TEMP\ct2_conv_venv"
   uv pip install --python "$env:TEMP\ct2_conv_venv\Scripts\python.exe" "ctranslate2>=4.5" "transformers>=4.40" "torch>=2.1" "huggingface_hub" "safetensors"
   & "$env:TEMP\ct2_conv_venv\Scripts\ct2-transformers-converter.exe" `
     --model biodatlab/whisper-th-large-v3-combined `
     --output_dir "C:\Users\pc-server\tools\models\whisper-th-large-v3-combined-ct2" `
     --copy_files tokenizer.json preprocessor_config.json --quantization float16
   # Then set TH_WHISPER_CT2 before running transcribe_two_engine.py
   $env:TH_WHISPER_CT2 = "C:\Users\pc-server\tools\models\whisper-th-large-v3-combined-ct2"
   ```
