#!/usr/bin/env python3
"""Day 7 (Lava Flows), part 1 — AI-generated solution.

Location instructions describe 2D positions in three forms:
  X is at a,b            — X is at fixed coordinates
  Y is +a,+b from X      — Y = X + (a, b)  (signs included in a, b)
  Z is between X and Y   — Z is exactly halfway between X and Y

The input also contains many extra unrelated instructions (including
references to undefined locations). Only the SHOVEL's dependency chain
must resolve; unrelated instructions are ignored by resolving lazily
from SHOVEL downward.

Resolution: memoized recursive evaluation with cycle detection. A name
with multiple definitions is ambiguous unless all definitions yield the
same coordinates (asserted). "Between" asserts an exact (even) midpoint,
as the puzzle promises ("exactly halfway").

Self-tests parse the official example instructions and the stated SHOVEL
coordinates from the locally cached puzzle page (cache/ is git-ignored;
no official content is stored in this tracked file).
"""
from collections import defaultdict
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent

P_AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
P_FROM = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
P_BET = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse_instructions(lines):
    defs = defaultdict(list)
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        m = P_AT.match(ln)
        if m:
            defs[m.group(1)].append(("at", int(m.group(2)), int(m.group(3))))
            continue
        m = P_FROM.match(ln)
        if m:
            defs[m.group(1)].append(
                ("from", int(m.group(2)), int(m.group(3)), m.group(4)))
            continue
        m = P_BET.match(ln)
        if m:
            defs[m.group(1)].append(("between", m.group(2), m.group(3)))
            continue
        raise ValueError(f"unparseable instruction: {ln!r}")
    return defs


def resolve_shovel(lines):
    """Resolve the SHOVEL's coordinates from the instruction lines."""
    defs = parse_instructions(lines)
    assert "SHOVEL" in defs, "no SHOVEL instruction found"
    memo: dict[str, tuple[int, int]] = {}

    def res(name, stack):
        if name in memo:
            return memo[name]
        if name in stack:
            raise ValueError(f"cycle in dependency chain at {name}")
        assert name in defs, f"{name} is referenced but never defined"
        vals = set()
        for d in defs[name]:
            if d[0] == "at":
                vals.add((d[1], d[2]))
            elif d[0] == "from":
                b = res(d[3], stack | {name})
                vals.add((b[0] + d[1], b[1] + d[2]))
            else:  # between
                a = res(d[1], stack | {name})
                b = res(d[2], stack | {name})
                sx, sy = a[0] + b[0], a[1] + b[1]
                if sx % 2 or sy % 2:
                    raise ValueError(f"{name}: midpoint not exact ({sx},{sy})")
                vals.add((sx // 2, sy // 2))
        if len(vals) != 1:
            raise ValueError(f"{name}: conflicting definitions {sorted(vals)}")
        memo[name] = vals.pop()
        return memo[name]

    return res("SHOVEL", frozenset())


def example_from_cache():
    """Return (example_instruction_lines, stated_shovel) from the cache."""
    page = ROOT / "cache" / "pages" / "day7.html"
    if not page.exists():
        return None
    body = page.read_text()
    m = re.search(r"<pre><code>(.*?)</code></pre>", body, re.S)
    if not m:
        return None
    lines = [ln for ln in html_mod.unescape(m.group(1)).strip("\n").split("\n")
             if ln.strip()]
    plain = html_mod.unescape(re.sub(r"<[^>]+>", "", body))
    sm = re.search(r"SHOVEL is at \**(-?\d+),(-?\d+)\**", plain)
    stated = (int(sm.group(1)), int(sm.group(2))) if sm else None
    return lines, stated


def main() -> int:
    ex = example_from_cache()
    if ex is None:
        print("warning: cached puzzle page unavailable; skipping example test",
              file=sys.stderr)
    else:
        lines, stated = ex
        got = resolve_shovel(lines)
        if stated is not None:
            assert got == stated, f"example: got {got}, stated {stated}"
            print(f"example: SHOVEL {got[0]},{got[1]} (stated {stated}) PASS")
        else:
            print(f"example: SHOVEL {got[0]},{got[1]} (stated not parsed)")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        sys.setrecursionlimit(100000)
        x, y = resolve_shovel(data.splitlines())
        print(f"{x},{y}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
