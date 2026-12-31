#!/usr/bin/env python3
"""Show the state of each fixer from its status file.

Each fixer writes <directory>/<name>.json, for example:

    {"step": "fix", "note": "changing the rounding in total()"}

The time of the last update is the time the file was last changed.
"""
import argparse
import json
import sys
import time
from pathlib import Path


def positive(text):
    value = float(text)
    if not value > 0:
        raise argparse.ArgumentTypeError("must be more than 0")
    return value


def read(path):
    """Return (step, note). A file that cannot be read is reported, not fatal."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return "unreadable", str(error)
    if not isinstance(data, dict):
        return "unreadable", "not a JSON object"
    return str(data.get("step", "unknown")).strip().lower(), str(data.get("note") or "")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("directory", type=Path, help="folder with the status files")
    parser.add_argument("--stale", type=positive, default=15, metavar="MINUTES",
                        help="mark a fixer that has not reported for this long (default: 15)")
    args = parser.parse_args()

    # A note may contain characters that the terminal cannot show.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if not args.directory.is_dir():
        sys.exit(f"No such folder: {args.directory}")
    files = sorted(args.directory.glob("*.json"))
    if not files:
        print("No status files yet.")
        return

    now = time.time()
    for path in files:
        try:
            minutes = max(0.0, now - path.stat().st_mtime) / 60
        except OSError:
            continue
        step, note = read(path)
        if step in ("done", "blocked", "unreadable"):
            state = step.upper()
        elif minutes >= args.stale:
            state = "STALE"
        else:
            state = "OK"
        line = f"{state:<10} {path.stem}  step={step}  {minutes:.0f} min ago"
        print(f"{line}  {' '.join(note.split())}".rstrip())


if __name__ == "__main__":
    main()
