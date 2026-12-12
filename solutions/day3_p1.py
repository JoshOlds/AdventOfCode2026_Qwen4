#!/usr/bin/env python3
"""Day 3 (Foggy Forest), part 1 — AI-generated solution.

Count the number of grid-aligned squares whose four corners are all trees.
Any square side length >= 1 counts; squares may overlap or share edges.

Algorithm:
  For each pair of rows (r1 < r2), side s = r2 - r1. A square with these
  rows exists for every column pair (c, c+s) where all four corners are
  trees. Represent each row's tree columns as a bitmask; the columns that
  are trees in *both* rows are `m = mask[r1] & mask[r2]`. The number of
  valid column pairs for side s is popcount(m & (m >> s)): bit c is set in
  both m and (m >> s) exactly when columns c and c+s are both trees.
  Cost: O(R^2 * C) word operations — fast for the input's size.

Self-tests parse the official example maps from the locally cached puzzle
page (cache/ is git-ignored; no official content is stored in this tracked
file). If the cache is unavailable, the example tests are skipped with a
warning rather than hardcoding example grids.
"""
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent


def count_squares(grid: list[str]) -> int:
    """Count axis-aligned squares with all four corners on trees ('#')."""
    rows = len(grid)
    if rows == 0:
        return 0
    widths = {len(r) for r in grid}
    if len(widths) != 1:
        raise ValueError(f"ragged grid: widths {sorted(widths)}")
    cols = widths.pop()
    if set("".join(grid)) - {"#", "."}:
        raise ValueError("unexpected characters in grid")

    # Bitmask of tree columns per row (bit 0 = leftmost column).
    masks = [
        sum(1 << i for i, ch in enumerate(row) if ch == "#") for row in grid
    ]

    total = 0
    for r1 in range(rows):
        m1 = masks[r1]
        if not m1:
            continue
        for r2 in range(r1 + 1, rows):
            m = m1 & masks[r2]
            if not m:
                continue
            s = r2 - r1
            # Columns c with c and c+s both trees in both rows.
            total += bin(m & (m >> s)).count("1")
    return total


def _naive_count(grid: list[str]) -> int:
    """Straightforward O(R^2 * C^2) reference implementation (tests only)."""
    rows, cols = len(grid), len(grid[0])
    trees = [[c == "#" for c in row] for row in grid]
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
    """Parse official example grids + stated totals from the cached page.

    Returns a list of (grid_lines, expected_count). Expected totals come
    from the prose sections (they are small integers, not puzzle content).
    """
    page = ROOT / "cache" / "pages" / "day3.html"
    if not page.exists():
        return []
    body = page.read_text()
    blocks = re.findall(r"<pre><code>(.*?)</code></pre>", body, re.S)
    grids = []
    for b in blocks:
        # One example map wraps some '#' characters in <em> emphasis tags;
        # stripping the tags recovers the intended grid characters.
        content = re.sub(r"</?em>", "", html_mod.unescape(b)).strip("\n")
        grids.append(content.split("\n"))
    # Stated totals in prose order: one-square x4, two-squares x4, 5, 30.
    expected = [1, 1, 1, 1, 2, 2, 2, 2, 5, 30]
    if len(grids) != len(expected):
        print(f"warning: found {len(grids)} example blocks, expected "
              f"{len(expected)}; example tests may be incomplete", file=sys.stderr)
    return list(zip(grids, expected))


def main() -> int:
    # Self-tests: every official example map must match its stated total,
    # and the fast bitmask method must agree with the naive reference.
    examples = examples_from_cache()
    if not examples:
        print("warning: cached puzzle page unavailable; skipping example tests",
              file=sys.stderr)
    for grid, expected in examples:
        got = count_squares(grid)
        assert got == expected, f"example {grid[0]!r}...: got {got}, expected {expected}"
        assert got == _naive_count(grid), "bitmask vs naive disagreement"
    if examples:
        print(f"example tests: {len(examples)}/{len(examples)} PASS")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        grid = data.splitlines()
        print(count_squares(grid))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
