"""Register Windows CUDA/cuDNN DLL directories for CTranslate2 (faster-whisper) and probe GPU readiness.

When nvidia-cublas-cu12 / nvidia-cudnn-cu12 wheels are installed via `uv run --group asr`,
their DLLs live under site-packages/nvidia/<pkg>/bin, which Windows does not search by default.
Call `setup()` before importing or constructing a CTranslate2 WhisperModel.
"""
from __future__ import annotations

import ctypes
import glob
import os
import site
import sys
from typing import List, Tuple

_DLL_HANDLES: List[object] = []


def _candidate_dll_dirs() -> List[str]:
    roots = list(site.getsitepackages())
    user_site = site.getusersitepackages()
    if user_site:
        roots.append(user_site)
    # Also include active venv site-packages explicitly
    prefix_sp = os.path.join(sys.prefix, "Lib", "site-packages")
    if os.path.isdir(prefix_sp) and prefix_sp not in roots:
        roots.insert(0, prefix_sp)

    dirs: List[str] = []
    seen = set()
    for root in roots:
        for pattern in (
            os.path.join(root, "nvidia", "*", "bin"),
            os.path.join(root, "torch", "lib"),
        ):
            for path in sorted(glob.glob(pattern)):
                norm = os.path.normcase(os.path.abspath(path))
                if os.path.isdir(path) and norm not in seen:
                    seen.add(norm)
                    dirs.append(path)
    return dirs


def setup() -> List[str]:
    """Add pip-installed CUDA/cuDNN DLL folders to Windows DLL search path and PATH."""
    if sys.platform != "win32":
        return []
    added: List[str] = []
    cur_path = os.environ.get("PATH", "")
    path_parts = [p for p in cur_path.split(os.pathsep) if p]
    norm_existing = {os.path.normcase(os.path.abspath(p)) for p in path_parts if p}

    for d in _candidate_dll_dirs():
        try:
            _DLL_HANDLES.append(os.add_dll_directory(d))
        except OSError:
            pass
        norm = os.path.normcase(os.path.abspath(d))
        if norm not in norm_existing:
            path_parts.insert(0, d)
            norm_existing.add(norm)
        added.append(d)
    if added:
        os.environ["PATH"] = os.pathsep.join(path_parts)
    return added


def _can_load_dll(name: str) -> bool:
    if sys.platform != "win32":
        return True
    try:
        ctypes.WinDLL(name)
        return True
    except OSError:
        return False


def detect_gpu_memory_mib() -> int:
    """Return first NVIDIA GPU total VRAM in MiB via nvidia-smi, or 0 if unknown."""
    import subprocess

    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        ).strip()
        first = out.splitlines()[0].strip()
        return int(first)
    except Exception:
        return 0


def select_device(
    requested_device: str = "auto",
    requested_compute: str = "auto",
) -> Tuple[str, str, str]:
    """Choose (device, compute_type, reason) for faster-whisper (CTranslate2).

    Emits a clear warning reason whenever falling back to CPU so callers can surface it.
    """
    setup()
    if requested_device == "cpu":
        ct = "int8" if requested_compute == "auto" else requested_compute
        return "cpu", ct, "explicit --device cpu requested"

    try:
        import ctranslate2
    except ImportError as exc:
        ct = "int8" if requested_compute == "auto" else requested_compute
        return "cpu", ct, f"ctranslate2 not importable ({exc})"

    try:
        n_cuda = int(ctranslate2.get_cuda_device_count())
    except Exception as exc:
        ct = "int8" if requested_compute == "auto" else requested_compute
        return "cpu", ct, f"CUDA device query failed ({exc})"

    if n_cuda < 1:
        ct = "int8" if requested_compute == "auto" else requested_compute
        return "cpu", ct, "no CUDA GPU detected by CTranslate2"

    missing = [dll for dll in ("cublas64_12.dll", "cudnn64_9.dll") if not _can_load_dll(dll)]
    if missing:
        ct = "int8" if requested_compute == "auto" else requested_compute
        return (
            "cpu",
            ct,
            f"missing CUDA runtime DLL(s) for CTranslate2: {', '.join(missing)} "
            "(install with `uv sync --group asr`)",
        )

    vram = detect_gpu_memory_mib()
    if requested_compute == "auto":
        # 4 GB GPUs (e.g. GTX 1650) fit large-v3/medium much more safely in int8_float16
        ct = "int8_float16" if (0 < vram <= 6144) else "float16"
    else:
        ct = requested_compute
    vram_note = f"{vram} MiB VRAM" if vram else "VRAM unknown"
    return "cuda", ct, f"CUDA ready ({n_cuda} device(s), {vram_note}, compute_type={ct})"


if __name__ == "__main__":
    dirs = setup()
    dev, ct, reason = select_device()
    print(f"added_dll_dirs={len(dirs)}")
    for d in dirs:
        print(f"  - {d}")
    print(f"selected_device={dev}")
    print(f"selected_compute_type={ct}")
    print(f"reason={reason}")
