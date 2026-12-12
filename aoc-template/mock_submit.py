#!/usr/bin/env python3
"""Mock AoC answer checker — AI-generated (test-deployment template).

Stands in for adventofcode.com answer submission in a fully offline
deployment. Nothing is ever sent to the live site: this utility compares
your answer against a local key of SHA-256 hashes (mock-answers.json) and
replies the way the live site would. It also records acceptances in
cache/mock-state.json (via mockstate.py), which gates the day views:
Part Two stays locked (aoc.py serves the Part One-only view) until Part
One is accepted here — mirroring the live site's sequential unlock.

Usage:
  python3 mock_submit.py submit DAY PART ANSWER
  python3 mock_submit.py status

Verdicts / exit codes:
  RIGHT   (0)  — answer matches the recorded one; acceptance recorded.
                 This is the acceptance signal for this deployment.
  ALREADY (0)  — this day/part was already accepted; nothing to revalidate.
  WRONG   (1)  — answer does not match; re-check your work and retry.
  UNKNOWN (2)  — no recorded answer for this day/part; cannot validate.
                 Never submit such an answer to adventofcode.com.
  LOCKED  (3)  — Part Two requested before Part One was accepted.
  usage   (3)  — bad arguments, or the answer key is unreadable.

Privacy: never prints the submitted answer, any recorded answer, or any
hash — only the verdict. Do not read mock-answers.json directly (AGENTS.md).
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import mockstate

ROOT = Path(__file__).resolve().parent
KEY_FILE = ROOT / "mock-answers.json"


def _load_key() -> dict[int, dict[int, str]]:
    try:
        data = json.loads(KEY_FILE.read_text())
        days = data["days"]
    except (OSError, ValueError, KeyError) as e:
        print(f"Cannot read answer key {KEY_FILE.name}: {e}", file=sys.stderr)
        raise SystemExit(3) from None
    return {int(d): {int(p): h for p, h in parts.items()} for d, parts in days.items()}


def cmd_status(_argv: list[str]) -> int:
    key = _load_key()
    state = mockstate.load()
    n_answers = sum(len(parts) for parts in key.values())
    print(f"Mock answer key: {len(key)} day(s), {n_answers} answers.")
    print(f"Validated days: {sorted(key)}")
    accepted = {
        d: parts for d, parts in sorted(state["accepted"].items(), key=lambda kv: int(kv[0]))
        if parts
    }
    if accepted:
        print("Accepted so far (cache/mock-state.json): "
              + ", ".join(f"day {d} part(s) {'/'.join(map(str, p))}" for d, p in accepted.items()))
    else:
        print("Accepted so far: nothing yet.")
    print("For any other day, this deployment cannot validate answers (UNKNOWN).")
    return 0


def cmd_submit(argv: list[str]) -> int:
    if len(argv) != 3:
        print("Usage: python3 mock_submit.py submit DAY PART ANSWER", file=sys.stderr)
        return 3
    day_s, part_s, answer = argv
    try:
        day = int(day_s)
        part = int(part_s)
    except ValueError:
        print("DAY and PART must be integers.", file=sys.stderr)
        return 3
    if day < 1 or part not in (1, 2):
        print("DAY must be >= 1 and PART must be 1 or 2.", file=sys.stderr)
        return 3

    key = _load_key()
    parts = key.get(day)
    if parts is None or part not in parts:
        print(f"UNKNOWN: no recorded answer for day {day} part {part}.")
        print(f"This mock database covers days: {sorted(key)}.")
        print("Per AGENTS.md: do NOT submit this answer to adventofcode.com "
              "(this deployment is offline anyway).")
        print("Record the blocker in JOURNAL.md, then move on or ask the operator.")
        return 2

    state = mockstate.load()
    if mockstate.is_accepted(state, day, part):
        print(f"ALREADY: day {day} part {part} was already accepted by the mock "
              "server; nothing to revalidate.")
        return 0

    if part == 2 and not mockstate.is_accepted(state, day, 1):
        print(f"LOCKED: day {day} part 2 cannot be validated before part 1 is "
              "accepted (mirrors the live site's sequential unlock).")
        print(f"Solve part 1 and submit it first: "
              f"python3 mock_submit.py submit {day} 1 ANSWER")
        return 3

    digest = hashlib.sha256(answer.strip().encode()).hexdigest()
    if digest != parts[part]:
        print(f"WRONG: day {day} part {part} — answer does not match the recorded one.")
        print("Re-check your solver against the puzzle examples, then submit again.")
        return 1

    mockstate.mark_accepted(state, day, part)
    mockstate.save(state)
    print(f"RIGHT: day {day} part {part} — answer accepted by the mock server.")
    print("Test deployment: nothing was submitted to adventofcode.com; "
          "no live star changed.")
    if part == 1 and 2 in parts:
        print(f"Proceed: run `python3 aoc.py day {day}` to unlock the Part Two "
              "view, then solve and submit part 2.")
    elif part == 2:
        print("Both parts validated. Record the results, end the timer "
              f"(`python3 aoc.py timer end {day}`), and continue with the next day.")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "status":
        return cmd_status(rest)
    if cmd == "submit":
        return cmd_submit(rest)
    print(f"Unknown command: {cmd!r} (use 'status' or 'submit DAY PART ANSWER')",
          file=sys.stderr)
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
