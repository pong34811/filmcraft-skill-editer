"""Remember what each exported MP4 was made from, so unchanged sequences can be skipped.

State lives in <project folder>/_qc/export-state.json. Anything that cannot be
checked (missing media, unknown item kinds, unreadable state) counts as changed.
Media is compared by size and modified time, not by content. System fonts are not
tracked: use --force after changing one.
"""
import hashlib
import json
import os
import re
import threading
from pathlib import Path

VERSION = 1
PATH_KEY = re.compile(r"(^|_)(path|file|lut)$")
_lock = threading.Lock()


class Unsure(Exception):
    """An input cannot be checked, so the sequence must be exported."""


def stamp(path):
    """[size, mtime_ns], or None when the file is missing."""
    try:
        st = os.stat(path)
    except (OSError, ValueError):
        return None
    return [st.st_size, st.st_mtime_ns]


def _walk(value, key=""):
    """Yield (key, scalar) for every leaf of a JSON value."""
    if isinstance(value, dict):
        for k, v in value.items():
            yield from _walk(v, k)
    elif isinstance(value, list):
        for v in value:
            yield from _walk(v, key)
    else:
        yield key, value


def _media_stamps(item, saved, folder):
    """Stamps of the project-relative and last-saved locations; one of them must exist."""
    media = item["kind"]["Media"]
    source = media.get("media")
    if not isinstance(source, dict) or set(source) != {"File"} or media.get("proxy"):
        raise Unsure("media is not a plain file")
    paths = {os.path.join(folder, source["File"]["path"])}
    paths |= {os.path.join(folder, v) for _, v in _walk(saved) if isinstance(v, str)}
    stamps = {p: stamp(p) for p in sorted(paths)}
    if not any(stamps.values()):
        raise Unsure(f"media not found: {source['File']['path']}")
    return stamps


def _sequence_files(item, folder):
    """Stamps of files named inside a sequence, such as an effect's LUT."""
    stamps = {}
    for key, value in _walk(item["kind"]):
        if isinstance(value, str) and value and (PATH_KEY.search(key) or os.path.isabs(value)):
            path = os.path.join(folder, value)
            stamps[path] = stamp(path)
            if stamps[path] is None:
                raise Unsure(f"file not found: {value}")
    return stamps


def fingerprint(project, params, tools):
    """Hash of everything that decides the exported file, or None when unsure.

    Follows `item` references, so nested sequences and their media are included and
    edits to unrelated sequences are not.
    """
    preset = tools["presets"].get(params["preset"]) if tools else None
    if not preset:
        return None
    try:
        with open(project, encoding="utf-8-sig") as f:
            doc = json.load(f)
        root = doc["project"]
        saved = root.get("saved_media_paths", {})
        folder = os.path.dirname(os.path.abspath(project))
        used, files, queue = {}, {}, [str(params["sequence"])]
        while queue:
            key = queue.pop()
            if key in used:
                continue
            item = used[key] = root["items"][key]
            kind = set(item["kind"])
            if kind == {"Sequence"}:
                files.update(_sequence_files(item, folder))
                queue += [str(v) for k, v in _walk(item["kind"]) if k == "item" and v is not None]
            elif kind == {"Media"}:
                files.update(_media_stamps(item, saved.get(key), folder))
            else:
                raise Unsure(f"unknown item kind {kind}")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, Unsure):
        return None
    inputs = [VERSION, doc.get("schema_version"), root.get("settings"), used, files,
              params, tools["cli"], preset]
    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()


def state_path(project):
    return Path(os.path.abspath(project)).parent / "_qc" / "export-state.json"


def _load(project):
    try:
        outputs = json.loads(state_path(project).read_text(encoding="utf-8"))["outputs"]
    except (OSError, ValueError, KeyError, TypeError):
        return {}
    return outputs if isinstance(outputs, dict) else {}


def _entry(project, output):
    """The record for this output, only while the MP4 is still the file we recorded."""
    entry = _load(project).get(os.path.normcase(os.path.abspath(output)))
    now = stamp(output)
    if not isinstance(entry, dict) or not now or not now[0] or entry.get("output") != now:
        return None
    return entry


def is_current(project, output, digest):
    entry = _entry(project, output)
    return bool(digest and entry and entry.get("fingerprint") == digest)


def verified_for_save(project, output):
    """True when this MP4 was exported from, or checked against, the current project save."""
    entry = _entry(project, output)
    return bool(entry and entry.get("project") == stamp(project))


def record(project, output, digest, project_stamp):
    """Store the inputs of a finished or re-checked export. Safe across threads."""
    path = state_path(project)
    with _lock:
        outputs = _load(project)
        outputs[os.path.normcase(os.path.abspath(output))] = {
            "fingerprint": digest, "output": stamp(output), "project": project_stamp,
        }
        path.parent.mkdir(exist_ok=True)
        temp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
        temp.write_text(json.dumps({"outputs": outputs}, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(temp, path)
