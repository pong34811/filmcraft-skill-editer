"""Content-addressed cache for ASR results. Standard library only.

One JSON file per clip and engine, named by a hash of everything that decides the text.
Any change (audio, model, compute type, VAD, decoding, library version) is a different
name, so entries are never invalidated and deleting the folder is always safe.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from importlib import metadata

SCHEMA = 1  # bump when the entry layout or the processing outside the key changes
SAMPLE = 1 << 20


def versions():
    found = {name: metadata.version(name) for name in ("faster-whisper", "ctranslate2")}
    # FFmpeg filters the audio before speech detection, so it can move the chunk times.
    text = subprocess.check_output(["ffmpeg", "-version"], text=True)
    return {**found, "ffmpeg": text.splitlines()[0]}


def fingerprint(entry):
    """Size and time alone can match for two models, so sample both ends of the file too."""
    stat = os.stat(entry.path)
    digest = hashlib.sha256()
    with open(entry.path, "rb") as fh:
        digest.update(fh.read(SAMPLE))
        fh.seek(max(0, stat.st_size - SAMPLE))
        digest.update(fh.read(SAMPLE))
    return [entry.name, stat.st_size, stat.st_mtime_ns, digest.hexdigest()]


def model_identity(model, resolve):
    """Identify model weights without loading them, or None when they are not on disk.

    resolve(name) returns the local snapshot folder of a Hugging Face model.
    """
    try:
        path = os.path.normpath(model if os.path.isdir(model) else resolve(model))
        parent, name = os.path.split(path)
        if os.path.basename(parent) == "snapshots":
            return f"{os.path.basename(os.path.dirname(parent))}@{name}"
        with os.scandir(path) as entries:
            return sorted(fingerprint(entry) for entry in entries if entry.is_file())
    except (OSError, ValueError):
        return None


def entry_path(folder, **params):
    text = json.dumps({"schema": SCHEMA, **params}, sort_keys=True, ensure_ascii=False)
    return os.path.join(folder, hashlib.sha256(text.encode("utf-8")).hexdigest() + ".json")


def load(path):
    """Return {dur, clips, text}, or None when the entry is missing or damaged."""
    try:
        with open(path, encoding="utf-8") as fh:
            entry = json.load(fh)
        if len(entry["clips"]) == len(entry["text"]) and entry["dur"] >= 0:
            return entry
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


def save(path, entry):
    """Write atomically. The cache is optional, so a failure only warns."""
    temp = None
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fd, temp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".part")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(entry, fh, ensure_ascii=False, indent=1)
        os.replace(temp, path)
    except OSError as exc:
        print(f"WARNING: ASR cache not saved: {exc}", file=sys.stderr, flush=True)
        if temp and os.path.exists(temp):
            os.unlink(temp)
