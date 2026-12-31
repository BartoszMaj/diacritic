#!/usr/bin/env python3
"""Check a refactoring plan.

  plan.py check plan.json [--max N]
      Validate the plan and print the waves that remain. Changes in one wave
      share no files, and everything they depend on is integrated by then.

  plan.py scope plan.json ID --worktree PATH --base REF
      List files that a change touched outside the ones in its proposal,
      including uncommitted and untracked files.

Exit codes: 0 fine, 1 a problem in the plan or the scope, 2 wrong usage.
"""
import argparse
import json
import posixpath
import subprocess
import sys

STATUSES = {"proposed", "approved", "rejected", "in_progress", "integrated", "dropped"}
REMAINING = {"proposed", "approved", "in_progress"}
RISKS = {"low", "medium", "high"}


def covers(entry, path):
    """True if a plan entry (a file, or a directory ending in /) includes path."""
    return entry == path or (entry.endswith("/") and path.startswith(entry))


def overlap(a, b):
    """The entries of a that include, or are included in, an entry of b."""
    return sorted({x for x in a for y in b if covers(x, y) or covers(y, x)})


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            plan = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"Cannot read {path}: {e}")
    if not isinstance(plan, dict) or not isinstance(plan.get("changes"), list):
        sys.exit(f'{path}: expected an object with a "changes" list')
    return plan


def validate(changes):
    problems = []
    seen = set()
    for n, c in enumerate(changes, 1):
        if not isinstance(c, dict) or not isinstance(c.get("id"), str) or not c["id"]:
            problems.append(f"change {n}: needs an id")
            continue
        cid = c["id"]
        if cid in seen:
            problems.append(f"{cid}: the id is used twice")
        seen.add(cid)
        if c.get("status") not in STATUSES:
            problems.append(f"{cid}: status must be one of {', '.join(sorted(STATUSES))}")
        if c.get("risk") not in RISKS:
            problems.append(f"{cid}: risk must be low, medium, or high")
        files = c.get("files")
        if not isinstance(files, list) or not files or not all(isinstance(f, str) and f for f in files):
            problems.append(f"{cid}: needs a list of files")
        else:
            for f in files:
                clean = posixpath.normpath(f) + ("/" if f.endswith("/") else "")
                if f.startswith("/") or clean != f or clean.startswith("..") or clean == "./":
                    problems.append(f"{cid}: write {f!r} as a plain path from the repository root")
        deps = c.get("depends_on", [])
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            problems.append(f"{cid}: depends_on must be a list of ids")
    if problems:
        return problems

    by_id = {c["id"]: c for c in changes}
    for c in changes:
        for d in c.get("depends_on", []):
            if d not in by_id:
                problems.append(f"{c['id']}: depends on {d}, which is not in the plan")
            elif c["status"] in REMAINING and by_id[d]["status"] in {"rejected", "dropped"}:
                problems.append(f"{c['id']}: depends on {d}, which is {by_id[d]['status']}")
            elif c["status"] in {"approved", "in_progress"} and by_id[d]["status"] == "proposed":
                problems.append(f"{c['id']}: depends on {d}, which is not approved")
    return problems


def make_waves(changes, limit):
    """Return (waves, stuck). Stuck changes depend on each other in a circle."""
    done = {c["id"] for c in changes if c["status"] == "integrated"}
    left = [c for c in changes if c["status"] in REMAINING]
    left.sort(key=lambda c: c["status"] != "in_progress")  # keep their files taken
    waves = []
    while left:
        wave = []
        for c in left:
            ready = all(d in done for d in c.get("depends_on", []))
            free = not any(overlap(c["files"], w["files"]) for w in wave)
            if ready and free and len(wave) < limit:
                wave.append(c)
        if not wave:
            return waves, left
        waves.append(wave)
        done |= {c["id"] for c in wave}
        left = [c for c in left if c["id"] not in done]
    return waves, []


def check(args):
    changes = load(args.plan)["changes"]
    problems = validate(changes)
    if problems:
        print("Problems:")
        for p in problems:
            print(f"  - {p}")
        return 1
    waves, stuck = make_waves(changes, args.max)
    if stuck:
        print("These changes wait for each other: " + ", ".join(c["id"] for c in stuck))
        return 1
    if not waves:
        print("No changes remain.")
    for n, wave in enumerate(waves, 1):
        print(f"Wave {n}:")
        for c in wave:
            print(f"  {c['id']}  [{c['risk']}, {c['status']}]  {c.get('title', '')}")
    return 0


def git(worktree, *command):
    r = subprocess.run(["git", "-C", worktree, *command], capture_output=True)
    if r.returncode:
        sys.exit(f"git {' '.join(command)} failed: {r.stderr.decode(errors='replace').strip()}")
    return {p for p in r.stdout.decode(errors="surrogateescape").split("\0") if p}


def scope(args):
    changes = load(args.plan)["changes"]
    problems = validate(changes)
    if problems:
        sys.exit("Fix the plan first: " + "; ".join(problems))
    change = next((c for c in changes if c["id"] == args.id), None)
    if change is None:
        sys.exit(f"{args.id} is not in the plan")
    # Renames are off so that both the old and the new path are listed.
    touched = git(args.worktree, "diff", "--name-only", "--no-renames", "-z", f"{args.base}...HEAD")
    touched |= git(args.worktree, "diff", "--name-only", "--no-renames", "-z", "HEAD")
    root = subprocess.run(["git", "-C", args.worktree, "rev-parse", "--show-toplevel"],
                          capture_output=True, text=True).stdout.strip()
    touched |= git(root, "ls-files", "--others", "--exclude-standard", "-z")
    outside = sorted(p for p in touched if not any(covers(f, p) for f in change["files"]))
    unused = sorted(f for f in change["files"] if not any(covers(f, p) for p in touched))
    print(f"{args.id}: {len(touched)} files touched, {len(outside)} outside the proposal")
    for p in outside:
        print(f"  outside: {ascii(p) if not p.isprintable() else p}")
    for f in unused:
        print(f"  listed but not touched: {f}")
    return 1 if outside else 0


def positive(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return n


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("check", help="validate the plan and print the waves")
    p.add_argument("plan")
    p.add_argument("--max", type=positive, default=4, help="most changes in one wave (default 4)")
    p.set_defaults(run=check)
    p = commands.add_parser("scope", help="find files touched outside the proposal")
    p.add_argument("plan")
    p.add_argument("id")
    p.add_argument("--worktree", required=True)
    p.add_argument("--base", required=True, help="the branch or commit the change started from")
    p.set_defaults(run=scope)
    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
