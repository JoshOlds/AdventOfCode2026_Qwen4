#!/usr/bin/env python3
"""Day 2 (Fulminating Farmland), part 1 — AI-generated solution.

Waypoints repeat the cycle r,o,y,g,b,v at positions 0..5. The robot starts
at position 0 (red). Each program letter c moves the robot to the very next
waypoint of color c: distance = (pos(c) - pos) mod 6, or 6 if that is 0.
The answer is the total distance traveled.

Self-tests parse the official examples from the locally cached puzzle page
(cache/ is git-ignored; no official content is stored in this tracked file).
"""
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
CYCLE = "roygbv"


def solve(program: str) -> int:
    pos = 0  # red
    total = 0
    for c in program.strip():
        d = (CYCLE.index(c) - pos) % 6
        if d == 0:
            d = 6
        pos = (pos + d) % 6
        total += d
    return total


def examples_from_cache():
    page = ROOT / "cache" / "pages" / "day2.html"
    if not page.exists():
        return []
    body = page.read_text()
    m = re.search(r"<pre><code>(.*?)</code></pre>", body, re.S)
    if not m:
        return []
    block = html_mod.unescape(m.group(1))
    # The first code block is the infinite waypoint line; the example programs
    # and expected totals appear in prose: "program X would travel ... of *N*".
    out = []
    for pm in re.finditer(
        r"program of (\*?\*?)([a-z]+)\1 would travel a total distance of \*?(\d+)\*?",
        block,
    ):
        out.append((pm.group(2), int(pm.group(3))))
    # Also the inline prose examples ("A robot with program roygbv ... *11*.")
    plain = html_mod.unescape(re.sub(r"<[^>]+>", "", body))
    for pm in re.finditer(
        r"program ([a-z]+) would travel a total distance of \*?(\d+)\*?", plain
    ):
        out.append((pm.group(1), int(pm.group(2))))
    # dedupe preserving order
    seen, res = set(), []
    for prog, exp in out:
        if (prog, exp) not in seen:
            seen.add((prog, exp))
            res.append((prog, exp))
    return res


def main() -> int:
    examples = examples_from_cache()
    if examples:
        for prog, expected in examples:
            got = solve(prog)
            assert got == expected, f"example {prog}: got {got}, expected {expected}"
            print(f"example {prog}: PASS ({expected})")
    else:
        print("WARNING: no examples parsed from cache; falling back to hand-checked set")
        for prog, expected in (("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)):
            got = solve(prog)
            assert got == expected, f"example {prog}: got {got}, expected {expected}"
            print(f"example {prog}: PASS ({expected})")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        print(solve(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
