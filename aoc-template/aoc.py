#!/usr/bin/env python3
"""Advent of Code 2026 offline access tool — AI-generated (test-deployment template).

FULLY OFFLINE variant of the experiment's aoc.py: no network access and no
credentials of any kind. Puzzle pages and inputs ship inside this folder as
pre-generated, sanitized snapshots (pages/, inputs/); nothing is fetched at
runtime and adventofcode.com is never contacted.

View gating (mirrors the live site's Part Two unlock):
  * `aoc.py day N` materializes the day's ACTIVE view into
    cache/pages/dayN.html and prints where it is. Before Part One is
    accepted by the mock server, the active view is the LOCKED snapshot
    (Part One only — on the live site Part Two is hidden until Part One is
    accepted). After `mock_submit.py` accepts Part One, the next
    `aoc.py day N` materializes the UNLOCKED snapshot (both parts).
  * Snapshots are sanitized at build time by the operator's tooling (no
    accepted-answer lines, no success banner, no answer form). Answers are
    validated only by mock_submit.py against the hash-only key
    mock-answers.json.

Commands:
  python3 aoc.py status                 # offline package integrity check
  python3 aoc.py calendar               # list days available in the package
  python3 aoc.py day N                  # materialize day N's active view
  python3 aoc.py input N                # summarize day N's input (content not shown)
  python3 aoc.py submit ...             # DISABLED — use mock_submit.py
  python3 aoc.py timer start|end|show N # per-day solving time records

This file contains no secrets and no puzzle content.
"""

from __future__ import annotations

import argparse
import hashlib
import html as html_mod
import json
import re
import sys
import time
from pathlib import Path

import mockstate

YEAR = 2026
BASE = f"https://adventofcode.com/{YEAR}"  # reference URLs only; never contacted

ROOT = Path(__file__).resolve().parent
SNAPS = ROOT / "pages"        # shipped sanitized snapshots (locked/unlocked)
INPUTS = ROOT / "inputs"      # shipped personalized inputs (sensitive)
CACHE = ROOT / "cache"
PAGES = CACHE / "pages"       # materialized active views
LOG = ROOT / "log"
TIMINGS = LOG / "timings.json"
KEY_FILE = ROOT / "mock-answers.json"


# ---------------------------------------------------------------------------
# infrastructure
# ---------------------------------------------------------------------------


def _ensure_dirs() -> None:
    for d in (CACHE, PAGES, LOG):
        d.mkdir(parents=True, exist_ok=True)


def _package_days() -> list[int]:
    """Days present in the offline package (any locked snapshot)."""
    if not SNAPS.exists():
        return []
    days = set()
    for p in SNAPS.glob("day*.locked.html"):
        m = re.fullmatch(r"day(\d+)\.locked\.html", p.name)
        if m:
            days.add(int(m.group(1)))
    return sorted(days)


def _key_coverage() -> dict[int, list[int]]:
    """Which days/parts the mock answer key can validate (no answer material)."""
    try:
        data = json.loads(KEY_FILE.read_text())
        return {
            int(d): sorted(int(p) for p in parts)
            for d, parts in data.get("days", {}).items()
        }
    except (OSError, ValueError):
        return {}


def _day_status(day: int) -> dict:
    state = mockstate.load()
    return {
        "locked": (SNAPS / f"day{day}.locked.html").exists(),
        "unlocked": (SNAPS / f"day{day}.unlocked.html").exists(),
        "input": (INPUTS / f"day{day}.txt").exists(),
        "accepted": mockstate.accepted_parts(state, day),
    }


# ---------------------------------------------------------------------------
# commands
# ---------------------------------------------------------------------------


def cmd_status(_args) -> int:
    _ensure_dirs()
    days = _package_days()
    if not days:
        print("Offline package EMPTY: no pages/ snapshots found.")
        return 1
    coverage = _key_coverage()
    print(f"Offline AoC {YEAR} package — {len(days)} day(s): {days}")
    issues: list[str] = []
    for day in days:
        st = _day_status(day)
        cov = coverage.get(day, [])
        print(
            f"  day {day:>2}: views locked={'Y' if st['locked'] else 'N'} "
            f"unlocked={'Y' if st['unlocked'] else '-'} "
            f"input={'Y' if st['input'] else 'N'} "
            f"mock-key={'/'.join(map(str, cov)) or '-'} "
            f"accepted={'/'.join(map(str, st['accepted'])) or '-'}"
        )
        if not st["locked"]:
            issues.append(f"day {day}: locked view missing")
        if not st["input"]:
            issues.append(f"day {day}: input missing")
        if st["accepted"] and not cov:
            issues.append(f"day {day}: acceptance recorded but not in mock key")
    if issues:
        print("Issues:")
        for i in issues:
            print(f"  - {i}")
        return 1
    print("Package OK. Workflow: `aoc.py day N` + `aoc.py input N`, solve, "
          "then `mock_submit.py submit N PART ANSWER`. No network, ever.")
    return 0


def cmd_calendar(_args) -> int:
    days = _package_days()
    if not days:
        print("Offline package EMPTY (no pages/ snapshots).")
        return 1
    print(f"Days available offline (from pages/): {days}")
    print("NOTE: the live calendar is not consulted — this deployment is offline.")
    for day in days:
        st = _day_status(day)
        if 2 in st["accepted"]:
            s = "both parts accepted"
        elif 1 in st["accepted"]:
            s = "part 1 accepted (part 2 view unlocked)"
        elif st["unlocked"]:
            s = "locked (part 2 view available after part 1 acceptance)"
        else:
            s = "locked (part 2 not in package yet)"
        print(f"  day {day}: {s}")
    return 0


def cmd_day(args) -> int:
    _ensure_dirs()
    day = args.day
    locked_path = SNAPS / f"day{day}.locked.html"
    if not locked_path.exists():
        print(f"Day {day} is not in the offline package (no pages/day{day}.locked.html).")
        print("Run `python3 aoc.py calendar` to list available days.")
        return 1
    unlocked_path = SNAPS / f"day{day}.unlocked.html"

    state = mockstate.load()
    p1_accepted = mockstate.is_accepted(state, day, 1)
    if p1_accepted and unlocked_path.exists():
        view, src = "unlocked", unlocked_path
    else:
        view, src = "locked", locked_path
        if p1_accepted:
            print(f"NOTE: day {day} part 1 accepted, but no unlocked snapshot "
                  "exists (part 2 not in the package yet); serving locked view.")

    dest = PAGES / f"day{day}.html"
    dest.write_text(src.read_text())

    # Auto-record the solving start on first materialization of a day's view.
    timings = _load_timings()
    if str(day) not in timings:
        rec = record_start(day, note="auto: first offline day-page view")
        if rec:
            print(f"Timer: solving start auto-recorded for day {day} at {rec['iso']}.")

    body = dest.read_text()
    title = re.search(r"<title>([^<]*)</title>", body)
    print(f"Day {day} active view: {view}")
    print(f"Title: {html_mod.unescape(title.group(1)) if title else '(unknown)'}")
    print(f"Read it at: {dest.relative_to(ROOT)} (regenerated from pages/ on "
          "every `aoc.py day` run)")
    print(f"Official source URL (reference only; never contacted): {BASE}/day/{day}")
    if view == "locked" and unlocked_path.exists():
        print("Part Two: LOCKED — accept Part One via "
              f"`python3 mock_submit.py submit {day} 1 ANSWER`, then re-run "
              "this command to unlock the Part Two view.")
    elif view == "unlocked":
        print("Part Two: present (unlocked after Part One acceptance).")
    else:
        print("Part Two: not in the offline package for this day yet.")
    return 0


def cmd_input(args) -> int:
    _ensure_dirs()
    path = INPUTS / f"day{args.day}.txt"
    if not path.exists():
        print(f"Day {args.day} input is not in the offline package (inputs/).")
        return 1
    data = path.read_bytes()
    lines = data.count(b"\n") + (0 if data.endswith(b"\n") or not data else 1)
    digest = hashlib.sha256(data).hexdigest()[:12]
    print(f"Input for day {args.day}: {path.relative_to(ROOT)}")
    print(f"  {len(data)} bytes, {lines} lines, sha256:{digest} (content not shown)")
    print("Pass this path to your solver; never print or record input contents.")
    return 0


def cmd_submit(args) -> int:
    """TEMPLATE: live submission is impossible here (fully offline)."""
    print("This deployment is fully offline: submission to adventofcode.com "
          "is impossible and forbidden.")
    print("Validate your answer for day", args.day, "part", args.part,
          "with the mock server:")
    print(f"  python3 mock_submit.py submit {args.day} {args.part} ANSWER")
    return 1


# ---------------------------------------------------------------------------
# per-day solving timers (same schema as the main project's aoc.py)
# ---------------------------------------------------------------------------


def _load_timings() -> dict:
    try:
        return json.loads(TIMINGS.read_text())
    except (OSError, ValueError):
        return {}


def _save_timings(data: dict) -> None:
    _ensure_dirs()
    TIMINGS.write_text(json.dumps(data, indent=2) + "\n")


def _now_record(note: str) -> dict:
    return {
        "epoch": round(time.time(), 3),
        "iso": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "note": note,
    }


def record_start(day: int, note: str = "manual", force: bool = False) -> dict | None:
    """Record the start of work on a day. Returns the record, or None if
    a start already exists and force is not set."""
    data = _load_timings()
    key = str(day)
    entry = data.setdefault(key, {})
    if "start" in entry and not force:
        return None
    entry["start"] = _now_record(note)
    entry.pop("end", None)
    entry.pop("elapsed_seconds", None)
    _save_timings(data)
    return entry["start"]


def record_end(day: int) -> dict | None:
    """Record the end (mock acceptance confirmed) and the elapsed time."""
    data = _load_timings()
    entry = data.get(str(day))
    if not entry or "start" not in entry:
        return None
    entry["end"] = _now_record("mock acceptance confirmed")
    entry["elapsed_seconds"] = round(entry["end"]["epoch"] - entry["start"]["epoch"], 1)
    _save_timings(data)
    return entry


def format_elapsed(seconds: float) -> str:
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}h {m:02d}m {s:02d}s"
    if m:
        return f"{m}m {s:02d}s"
    return f"{s}s"


def cmd_timer(args) -> int:
    _ensure_dirs()
    data = _load_timings()
    if args.timer_cmd == "start":
        rec = record_start(args.day, note="manual", force=args.reset)
        if rec is None:
            print(f"Day {args.day} already has a start record; use --reset to replace.")
            return 1
        print(f"Start recorded for day {args.day} at {rec['iso']} ({rec['note']}).")
        return 0
    if args.timer_cmd == "end":
        entry = record_end(args.day)
        if entry is None:
            print(f"No start record for day {args.day}; nothing to end.")
            return 1
        print(
            f"Day {args.day}: total solving time {format_elapsed(entry['elapsed_seconds'])} "
            f"({entry['start']['iso']} -> {entry['end']['iso']})."
        )
        print("Quoted this duration in log/solving-log.md for the day's entry.")
        return 0
    if args.timer_cmd == "show":
        if not data:
            print("No timing records yet.")
            return 0
        for day in sorted(data, key=int):
            e = data[day]
            s, en = e.get("start"), e.get("end")
            line = f"day {day}: "
            line += f"start {s['iso']} ({s.get('note','')})" if s else "start -"
            line += f", end {en['iso']}" if en else ", end -"
            if "elapsed_seconds" in e:
                line += f", elapsed {format_elapsed(e['elapsed_seconds'])}"
            print(line)
        return 0
    return 1


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("status", help="offline package integrity check")
    s.set_defaults(func=cmd_status)

    s = sub.add_parser("calendar", help="list days available in the offline package")
    s.set_defaults(func=cmd_calendar)

    s = sub.add_parser("day", help="materialize day N's active view (offline)")
    s.add_argument("day", type=int)
    s.set_defaults(func=cmd_day)

    s = sub.add_parser("input", help="summarize day N's offline input")
    s.add_argument("day", type=int)
    s.set_defaults(func=cmd_input)

    s = sub.add_parser(
        "submit", help="DISABLED — this deployment is offline; use mock_submit.py"
    )
    s.add_argument("day", type=int)
    s.add_argument("part", type=int, choices=(1, 2))
    s.add_argument("answer")
    s.set_defaults(func=cmd_submit)

    s = sub.add_parser("timer", help="per-day solving time records")
    timer_sub = s.add_subparsers(dest="timer_cmd", required=True)
    t = timer_sub.add_parser("start", help="record solving start for a day")
    t.add_argument("day", type=int)
    t.add_argument("--reset", action="store_true", help="replace an existing start")
    t = timer_sub.add_parser("end", help="record end + elapsed after mock acceptance")
    t.add_argument("day", type=int)
    t = timer_sub.add_parser("show", help="list all timing records")
    s.set_defaults(func=cmd_timer)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
