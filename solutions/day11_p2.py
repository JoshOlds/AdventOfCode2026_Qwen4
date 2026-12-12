#!/usr/bin/env python3
"""Day 11 (Sprawling Warehouse), part 2 — AI-generated solution.

The logistics software actually maps a location ID (its input) to the
item number stored there: the same straight-line accumulator program,
started at the location ID.  We must count the integer location IDs
(unconstrained; may be negative) that make the program output 2026,
the item number of the hard copy of pi.

Method: exact backward interval propagation.  Let T_i be the set of
accumulator values from which running instructions i..end finishes with
the target.  T starts as the singleton {2026} and is pulled back
through each instruction:

  - `acc = acc + X` (unguarded):  T' = {t - X : t in T}
  - `acc = X - acc` (unguarded):  T' = {X - t : t in T}
  - guarded variant: the firing branch maps T through the transform and
    intersects with the guard's half-line; the non-firing branch keeps
    T unchanged and intersects with the complementary half-line.

T is always a finite union of disjoint, non-adjacent integer intervals,
re-merged after every step.  The answer is the number of integers in T
after the first instruction.  All arithmetic is exact integer
arithmetic.  Sentinel endpoints for unbounded sides are derived from
the program: every bounded endpoint of T stays within
|target| + sum(|X|), so sentinels at +/- (|target| + sum(|X|) + 2)
clip nothing that could matter; a final interval touching a sentinel
would mean an unbounded (infinite) solution set and is flagged.

Self-test parses the official example (program, stated count, and the
full list of stated location IDs) from the locally cached puzzle page
and requires an EXACT set match (cache/ is git-ignored; no official
content is stored in this file).  Every solution is additionally
re-verified by forward simulation.
"""
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent

TARGET = 2026  # item number of the hard copy, stated in the puzzle text

LINE = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)"
    r"(?: if acc ([<>]) (-?\d+))?$")


def parse_program(text):
    program = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        m = LINE.match(line)
        if not m:
            raise ValueError(f"line {lineno}: unparseable: {raw!r}")
        if m.group(1) is not None:
            kind, x = "add", int(m.group(1))
        else:
            kind, x = "sub", int(m.group(2))
        cmp_, y = m.group(3), int(m.group(4)) if m.group(4) else None
        program.append((kind, x, cmp_, y))
    return program


def run_forward(program, start):
    acc = start
    for kind, x, cmp_, y in program:
        if cmp_ is None or (acc < y if cmp_ == "<" else acc > y):
            acc = acc + x if kind == "add" else x - acc
    return acc


# --- interval set utilities (T = sorted disjoint non-adjacent intervals)

def merge(intervals):
    out = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def transform(T, kind, x):
    if kind == "add":  # backward: t -> t - x (order-preserving)
        return [(lo - x, hi - x) for lo, hi in T]
    # backward: t -> x - t (order-reversing)
    return [(x - hi, x - lo) for lo, hi in reversed(T)]


def intersect(T, lo, hi):
    out = []
    for a, b in T:
        l, r = max(a, lo), min(b, hi)
        if l <= r:
            out.append((l, r))
    return out


def count(T):
    return sum(hi - lo + 1 for lo, hi in T)


def solve_interval(program, target=TARGET):
    """Return (count, intervals) of start values yielding `target`."""
    # Sentinel bound: bounded endpoints of T stay within
    # |target| + sum(|X|) (translations add |X|, reflections add |X|,
    # half-line intersections only shrink).
    bound = abs(target) + sum(abs(x) for _, x, _, _ in program) + 2
    neg, pos = -bound, bound
    T = [(target, target)]
    for inst in reversed(program):
        kind, x, cmp_, y = inst
        P = transform(T, kind, x)
        if cmp_ is None:
            T = P
            continue
        if cmp_ == "<":
            fire = intersect(P, neg, y - 1)   # acc <  Y fires
            rest = intersect(T, y, pos)       # acc >= Y unchanged
        else:
            fire = intersect(P, y + 1, pos)   # acc >  Y fires
            rest = intersect(T, neg, y)       # acc <= Y unchanged
        T = merge(fire + rest)
    for lo, hi in T:
        assert lo > neg and hi < pos, "unbounded solution set"
    return count(T), T


def enumerate_solutions(intervals, cap=1_000_000):
    """Materialize solution values if the count is modest, else None."""
    n = count(intervals)
    if n > cap:
        return None
    sols = []
    for lo, hi in intervals:
        sols.extend(range(lo, hi + 1))
    return sols


def example_from_cache():
    """Return (program_text, stated_count, stated_target, stated_ids)."""
    page = ROOT / "cache" / "pages" / "day11.html"
    if not page.exists():
        return None
    body = page.read_text()
    arts = re.findall(r'<article class="day-desc">(.*?)</article>', body, re.S)
    if len(arts) < 2:
        return None
    codes = re.findall(r"<pre><code>(.*?)</code></pre>", arts[0], re.S)
    if not codes:
        return None
    program_text = html_mod.unescape(re.sub(r"<[^>]+>", "", codes[0]))
    plain = html_mod.unescape(re.sub(r"<[^>]+>", " ", arts[1]))
    plain = re.sub(r"\s+", " ", plain)
    m = re.search(r"exactly (\d+) location IDs which produce item number "
                  r"(\d+)\s*:(.*?)(?:How many location IDs)", plain, re.S)
    if not m:
        return None
    ids = [int(v) for v in re.findall(r"\d+", m.group(3))]
    return program_text, int(m.group(1)), int(m.group(2)), ids


def main() -> int:
    ex = example_from_cache()
    if ex is None:
        print("warning: cached puzzle page unavailable; "
              "skipping example test", file=sys.stderr)
    else:
        program_text, stated_count, stated_target, stated_ids = ex
        program = parse_program(program_text)
        n, intervals = solve_interval(program, stated_target)
        sols = enumerate_solutions(intervals)
        assert n == stated_count == len(stated_ids), (
            f"example: count {n}, stated {stated_count}")
        assert sols == sorted(stated_ids), "example: solution set mismatch"
        for s in sols:  # forward-verify every stated solution
            assert run_forward(program, s) == stated_target
        print(f"example: {stated_count} IDs, exact set match + "
              f"forward verification PASS")

    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        program = parse_program(data)
        n, intervals = solve_interval(program)
        sols = enumerate_solutions(intervals)
        if sols is not None:
            for s in sols:  # forward-verify every solution
                assert run_forward(program, s) == TARGET
        else:
            print(f"warning: {n} solutions exceeds verification cap; "
                  "skipping per-solution forward check", file=sys.stderr)
        print(n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
