#!/usr/bin/env python3
"""Mock-submission state for the offline AoC template — AI-generated.

Single writer: mock_submit.py (records a day/part when the mock server says
RIGHT). Reader: aoc.py (chooses locked vs unlocked day views, mirroring the
live site's sequential Part Two unlock). State file: cache/mock-state.json —
{"accepted": {"<day>": [parts...]}}.

Deleting the state file (or cache/) resets gating and "already accepted"
feedback; the hash-only answer key (mock-answers.json) is unaffected.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE_FILE = ROOT / "cache" / "mock-state.json"


def load() -> dict:
    try:
        data = json.loads(STATE_FILE.read_text())
        accepted = data.get("accepted", {})
        return {
            "accepted": {
                str(d): sorted({int(p) for p in parts})
                for d, parts in accepted.items()
            }
        }
    except (OSError, ValueError):
        return {"accepted": {}}


def save(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")


def is_accepted(state: dict, day: int, part: int) -> bool:
    return part in state.get("accepted", {}).get(str(day), [])


def accepted_parts(state: dict, day: int) -> list[int]:
    return list(state.get("accepted", {}).get(str(day), []))


def mark_accepted(state: dict, day: int, part: int) -> bool:
    """Record acceptance; returns True if this call added it."""
    parts = state.setdefault("accepted", {}).setdefault(str(day), [])
    if part in parts:
        return False
    parts.append(part)
    parts.sort()
    return True
