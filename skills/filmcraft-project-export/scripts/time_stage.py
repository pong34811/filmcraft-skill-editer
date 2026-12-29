"""Time one pipeline command, inheriting its streams and exit status."""
import argparse
import json
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job", required=True, type=Path)
    parser.add_argument("stage", choices=("asr", "align", "export", "qc", "copy"))
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.job.is_dir() or not args.command:
        parser.error("provide an existing job directory and a command")

    # Windows may resolve bare python outside the active uv environment.
    if args.command[0] == "python":
        args.command[0] = sys.executable

    # Do not persist command arguments (paths, credentials, signed URLs).
    record = {"stage": args.stage, "started_utc": datetime.now(UTC).isoformat()}
    start = time.perf_counter()
    code = 1
    try:
        code = subprocess.run(args.command, check=False).returncode
    except OSError as exc:
        print(f"Cannot start command: {exc}", file=sys.stderr)
        code = 127
    except KeyboardInterrupt:
        code = 130
    finally:
        record.update(elapsed_s=time.perf_counter() - start, exit_code=code)
        path = args.job / "_qc" / "timing.jsonl"
        try:
            path.parent.mkdir(exist_ok=True)
            with path.open("a", encoding="utf-8") as log:
                log.write(json.dumps(record) + "\n")
        except OSError as exc:
            print(f"WARNING: timing not recorded: {exc}", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
