#!/usr/bin/env python3
"""Day 9 (Peaceful Parlor), part 1 — AI-generated solution.

A grid of tiles; each tile is an obstruction (#), a damaged trace (.), or
a known trace shape. Every trace connects in EXACTLY two directions:

    | up+down     - left+right
    F down+right  7 down+left
    L up+right    J up+left

Damaged traces are deduced by local constraint propagation to a fixpoint:
  (A) if exactly two neighboring tiles already connect INTO the damaged
      tile, its shape is forced to those two directions;
  (B) if exactly two of its four directions are still POSSIBLE (the other
      two hit the grid edge, an obstruction, or a known trace that does
      not connect back), its shape is forced to those two directions.
Propagate repeatedly until nothing changes. Tiles that remain '.' cannot
be deduced and contribute nothing to the print time.

Print time: base per shape (| 2, - 3, F 5, 7 7, L 11, J 13) times a
position factor (1 + row + 1000*col, 0-indexed), summed over all
non-'.' tiles.

Self-tests parse all three official examples (inputs, deduced final
grids, and stated print times) from the locally cached puzzle page
(cache/ is git-ignored; no official content is stored in this file).
"""
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent

DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
OPP = {"U": "D", "D": "U", "L": "R", "R": "L"}
SHAPE_CONN = {
    "|": {"U", "D"},
    "-": {"L", "R"},
    "F": {"D", "R"},
    "7": {"D", "L"},
    "L": {"U", "R"},
    "J": {"U", "L"},
}
CONN_SHAPE = {frozenset(v): k for k, v in SHAPE_CONN.items()}
BASE = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def propagate(grid):
    """Deduce damaged traces to a fixpoint; return the grid as strings."""
    rows = len(grid)
    cols = len(grid[0])
    shape = [list(row) for row in grid]

    def in_bounds(r, c):
        return 0 <= r < rows and 0 <= c < cols

    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for c in range(cols):
                if shape[r][c] != ".":
                    continue
                forced = set()
                impossible = set()
                for d, (dr, dc) in DIRS.items():
                    nr, nc = r + dr, c + dc
                    if not in_bounds(nr, nc):
                        impossible.add(d)
                        continue
                    ch = shape[nr][nc]
                    if ch == "#":
                        impossible.add(d)
                        continue
                    if ch == ".":
                        continue
                    if OPP[d] in SHAPE_CONN[ch]:
                        forced.add(d)
                    else:
                        impossible.add(d)
                possible = set(DIRS) - impossible
                inferred = None
                if len(forced) == 2:
                    inferred = CONN_SHAPE[frozenset(forced)]
                elif len(possible) == 2:
                    inferred = CONN_SHAPE[frozenset(possible)]
                if inferred is not None:
                    shape[r][c] = inferred
                    changed = True
    return ["".join(row) for row in shape]


def print_time(grid):
    """Sum base*position-factor over all non-'.' tiles."""
    return sum(
        BASE[ch] * (1 + r + 1000 * c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch in BASE
    )


def _code_blocks(text):
    """Return [(position, grid_lines)] for every <pre><code> block."""
    out = []
    for m in re.finditer(r"<pre><code>(.*?)</code></pre>", text, re.S):
        plain = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(1)))
        lines = [ln for ln in plain.splitlines() if ln.strip()]
        out.append((m.start(), lines))
    return out


def examples_from_cache():
    """Parse the three official examples from the cached page.

    Returns (ex6, ex3, ex10) where each is (input_grid, final_grid,
    stated_time); or None if the page/caches are unavailable.
    """
    page = ROOT / "cache" / "pages" / "day9.html"
    if not page.exists():
        return None
    body = page.read_text()
    m = re.search(r'<article class="day-desc">(.*?)</article>', body, re.S)
    if not m:
        return None
    art = m.group(1)
    blocks = _code_blocks(art)
    if len(blocks) < 8:
        return None

    def prose_between(a, b):
        return html_mod.unescape(re.sub(r"<[^>]+>", "", art[a:b]))

    # Example 1 (6x6): first block = input; final = last block before the
    # "This tiny mainboard" sentence; stated time precedes that sentence.
    anchor_tiny = art.find("This tiny mainboard")
    if anchor_tiny < 0:
        return None
    before = [b for pos, b in blocks if pos < anchor_tiny]
    if len(before) < 5:
        return None
    t6 = re.search(r"total print time would be\s+(\d+)",
                   prose_between(0, anchor_tiny))
    if not t6:
        return None
    ex6 = (before[0], before[-1], int(t6.group(1)))

    # Example 2 (3x3): first block after the tiny-mainboard sentence;
    # stated time in that sentence (between the sentence and the block).
    after_tiny_blocks = [(pos, b) for pos, b in blocks if pos > anchor_tiny]
    if not after_tiny_blocks:
        return None
    t3 = re.search(r"tiny mainboard would take\s+(\d+)",
                   prose_between(anchor_tiny, after_tiny_blocks[0][0]))
    if not t3:
        return None
    ex3 = (after_tiny_blocks[0][1], after_tiny_blocks[0][1],
           int(t3.group(1)))

    # Example 3 (10x10): input = first block after "larger mainboard";
    # final = block after the "resulting mainboard would take" sentence.
    anchor_big = art.find("larger mainboard")
    anchor_res = art.find("resulting mainboard would take")
    if anchor_big < 0 or anchor_res < 0:
        return None
    t10 = re.search(r"resulting mainboard would take\s+(\d+)",
                    prose_between(anchor_res - 200, anchor_res + 200))
    big_blocks = [(pos, b) for pos, b in blocks
                  if pos > anchor_big and pos < anchor_res]
    res_blocks = [(pos, b) for pos, b in blocks if pos > anchor_res]
    if not big_blocks or not res_blocks:
        return None
    ex10 = (big_blocks[0][1], res_blocks[0][1], int(t10.group(1)))

    return ex6, ex3, ex10


def main() -> int:
    ex = examples_from_cache()
    if ex is None:
        print("error: cached puzzle page unavailable; run "
              "`python3 aoc.py day 9 --refresh` first", file=sys.stderr)
        return 1
    for name, (inp, final, stated) in zip(("6x6", "3x3", "10x10"), ex):
        got_grid = propagate(inp)
        assert got_grid == final, (
            f"{name} example: deduced grid != stated final grid\n"
            f"got:\n{chr(10).join(got_grid)}\nstated:\n"
            f"{chr(10).join(final)}")
        got_time = print_time(final)
        assert got_time == stated, (
            f"{name} example: print time {got_time} != stated {stated}")
        print(f"{name} example: grid and print time {stated} PASS")

    if len(sys.argv) > 1:
        grid = (ROOT / "inputs" / sys.argv[1]).read_text().splitlines()
        grid = [row for row in grid if row.strip()]
        print(print_time(propagate(grid)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
