#!/usr/bin/env python3
"""Day 3 (Foggy Forest), part 2 — AI-generated solution.

Count squares whose four corners are trees, allowing ANY rotation (not
just grid-aligned). Verified against all official part-2 examples parsed
from the git-ignored cache, including the 7x7 full-tree map whose stated
total (196) exercises every rotation and size.

Algorithm:
  Every square is determined by one of its edges. For each unordered pair
  of tree positions (A, B), the vector v = B - A yields two candidate
  squares (one on each side of line AB) with the other two corners at
  B ± rot90(v) and A ± rot90(v); a candidate counts when both extra
  corners are trees. Each square is counted exactly once per edge (4
  times total), so the answer is count // 4. All corners are at integer
  coordinates because a 90-degree rotation maps integer vectors to
  integer vectors.

Self-tests parse the official example maps from the locally cached puzzle
page (cache/ is git-ignored; no official content is stored in this tracked
file). Expected totals are the small integers stated in the prose.
"""
from itertools import combinations
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent


def tree_positions(grid: list[str]) -> set[tuple[int, int]]:
    return {
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == "#"
    }


def count_squares_rotated(grid: list[str]) -> int:
    trees = sorted(tree_positions(grid))
    tset = set(trees)
    count = 0
    for (r1, c1), (r2, c2) in combinations(trees, 2):
        vr, vc = r2 - r1, c2 - c1
        # Candidate squares on both sides of line AB.
        for wr, wc in ((-vc, vr), (vc, -vr)):
            if (r2 + wr, c2 + wc) in tset and (r1 + wr, c1 + wc) in tset:
                count += 1
    return count // 4


def count_axis_aligned(grid: list[str]) -> int:
    """Reference count of axis-aligned squares only (cross-check)."""
    rows, cols = len(grid), len(grid[0])
    trees = [[ch == "#" for ch in row] for row in grid]
    total = 0
    for r1 in range(rows):
        for r2 in range(r1 + 1, rows):
            s = r2 - r1
            for c1 in range(cols - s):
                c2 = c1 + s
                if trees[r1][c1] and trees[r1][c2] and trees[r2][c1] and trees[r2][c2]:
                    total += 1
    return total


def examples_from_cache():
    """Parse part-2 example grids + stated totals from the cached page."""
    page = ROOT / "cache" / "pages" / "day3.html"
    if not page.exists():
        return []
    body = page.read_text()
    articles = re.findall(r'<article class="day-desc">(.*?)</article>', body, re.S)
    if len(articles) < 2:
        return []  # part two not yet released/available
    blocks = re.findall(r"<pre><code>(.*?)</code></pre>", articles[-1], re.S)
    grids = []
    for b in blocks:
        # Some example cells wrap '#' in <em> emphasis tags; strip them.
        content = re.sub(r"</?em>", "", html_mod.unescape(b)).strip("\n")
        grids.append(content.split("\n"))
    # Stated totals in prose order: one-square x4, six-squares x2, 5, 196.
    expected = [1, 1, 1, 1, 6, 6, 5, 196]
    if len(grids) != len(expected):
        print(f"warning: found {len(grids)} part-2 example blocks, expected "
              f"{len(expected)}; example tests may be incomplete", file=sys.stderr)
    return list(zip(grids, expected))


def main() -> int:
    examples = examples_from_cache()
    if not examples:
        print("warning: part-2 examples unavailable from cache; skipping tests",
              file=sys.stderr)
    for grid, expected in examples:
        got = count_squares_rotated(grid)
        assert got == expected, f"example {grid[0]!r}...: got {got}, expected {expected}"
        # Axis-aligned count must never exceed the all-rotations count.
        assert count_axis_aligned(grid) <= got
    if examples:
        print(f"example tests: {len(examples)}/{len(examples)} PASS")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        grid = data.splitlines()
        total = count_squares_rotated(grid)
        # Consistency: axis-aligned squares are a subset of all squares.
        axis = count_axis_aligned(grid)
        assert axis <= total, f"axis-aligned {axis} > rotated {total}"
        print(total)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
