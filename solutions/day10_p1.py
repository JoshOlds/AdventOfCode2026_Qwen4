#!/usr/bin/env python3
"""Day 10 (Icy Expanse), part 1 — AI-generated solution.

Regions (separated by blank lines) are mazes of walls (#), paths (.),
robots (@), and shelters (S); each region has equal counts of robots and
shelters. Each instruction moves one robot one step up/down/left/right;
robots may only stand on paths or shelters (never walls), and no two
robots may share a tile. For each region we need the fewest total
instructions to place every robot in its own shelter.

Because a robot's travel cost to a shelter is its shortest-path distance
and robots can always be scheduled to avoid interference (the official
example's stated minimum equals the plain sum of shortest-path
distances), the region minimum is a minimum-cost perfect matching
between robots and shelters:

  1. BFS from each robot over non-wall tiles gives the distance to each
     shelter (-1 if unreachable; those pairs are simply never chosen).
  2. Subset DP: process robots in order; dp[mask] = fewest instructions
     to assign the first popcount(mask) robots using exactly the
     shelters in mask. O(2^n * n) per region (n <= 12 in practice).

Part 1 answer = product of the per-region minima.

Self-test parses the official example (all three regions and the stated
per-region answers and product) from the locally cached puzzle page
(cache/ is git-ignored; no official content is stored in this file).
"""
from pathlib import Path
from collections import deque
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent


def parse_regions(text):
    """Split puzzle text into regions on blank lines."""
    regions = []
    for chunk in re.split(r"\n\s*\n", text.strip()):
        lines = [l for l in chunk.splitlines() if l.strip()]
        if lines:
            regions.append(lines)
    return regions


def bfs(grid, start):
    """Distances from start over non-'#' tiles; -1 if unreachable."""
    rows, cols = len(grid), len(grid[0])
    dist = [[-1] * cols for _ in range(rows)]
    sr, sc = start
    dist[sr][sc] = 0
    q = deque([(sr, sc)])
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if (0 <= nr < rows and 0 <= nc < cols
                    and grid[nr][nc] != "#" and dist[nr][nc] < 0):
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))
    return dist


def region_minimum(grid):
    """Fewest instructions to place every robot in its own shelter."""
    robots = [(r, c) for r, row in enumerate(grid)
              for c, ch in enumerate(row) if ch == "@"]
    shelters = [(r, c) for r, row in enumerate(grid)
                for c, ch in enumerate(row) if ch == "S"]
    n = len(robots)
    assert n == len(shelters), (
        f"robot/shelter count mismatch: {n} robots, {len(shelters)} shelters")
    cost = []
    for pos in robots:
        d = bfs(grid, pos)
        cost.append([d[sr][sc] for sr, sc in shelters])
    inf = float("inf")
    dp = [inf] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):
        if dp[mask] == inf:
            continue
        k = bin(mask).count("1")  # index of the next robot to assign
        if k == n:
            continue
        for j in range(n):
            if not (mask >> j) & 1 and cost[k][j] >= 0:
                nmask = mask | (1 << j)
                val = dp[mask] + cost[k][j]
                if val < dp[nmask]:
                    dp[nmask] = val
    result = dp[(1 << n) - 1]
    assert result < inf, "no complete assignment exists"
    return result


def example_from_cache():
    """Return (regions, stated_per_region, stated_product) or None."""
    page = ROOT / "cache" / "pages" / "day10.html"
    if not page.exists():
        return None
    body = page.read_text()
    art = re.search(r'<article class="day-desc">(.*?)</article>', body, re.S)
    if not art:
        return None
    code = re.search(r"<pre><code>(.*?)</code></pre>", art.group(1), re.S)
    if not code:
        return None
    # strip tags (the page wraps some tiles in <em> for emphasis)
    example = html_mod.unescape(re.sub(r"<[^>]+>", "", code.group(1)))
    regions = parse_regions(example)
    plain = html_mod.unescape(re.sub(r"<[^>]+>", "", art.group(1)))
    stated = [int(m) for m in re.findall(
        r"places? all (?:three|four|five|two|\d+) robots? in "
        r"(?:separate )?shelters is (\d+)", plain)]
    pm = re.search(r"this product is.*?=\s*(\d+)", plain)
    stated_product = int(pm.group(1)) if pm else None
    if len(stated) != len(regions):
        return None
    return regions, stated, stated_product


def main() -> int:
    ex = example_from_cache()
    if ex is None:
        print("warning: cached puzzle page unavailable; "
              "skipping example test", file=sys.stderr)
    else:
        regions, stated, stated_product = ex
        got = [region_minimum(reg) for reg in regions]
        assert got == stated, f"example: got {got}, stated {stated}"
        prod = 1
        for g in got:
            prod *= g
        if stated_product is not None:
            assert prod == stated_product, (
                f"example: product {prod}, stated {stated_product}")
        print(f"example: per-region {got}, product {prod} PASS")

    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        regions = parse_regions(data)
        product = 1
        for reg in regions:
            product *= region_minimum(reg)
        print(product)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
