#!/usr/bin/env python3
"""Day 10 (Icy Expanse), part 2 — AI-generated solution.

Broadcast mode: one instruction is sent to every robot of a region; each
robot moves one step in that direction if the target tile is open (not
'#'), otherwise it stays put (robots standing in shelters still move).
For each region we need the fewest instructions such that every robot
stands on a shelter at the same time.  Part 2 answer = product of the
per-region minima.

Key structure of the puzzle input: every robot sits in its own connected
component of open tiles, and each component holds exactly one shelter.
Robots therefore can never interact (they cannot even share a tile), so
the joint configuration space factors into per-robot positions, and the
region minimum is the shortest instruction word that drives every robot
automaton into its shelter state simultaneously.

Algorithm (per region):
  1. BFS each robot's component; index its tiles; build the four
     per-robot transition tables (a blocked move leaves the robot put)
     and the in-component distance-to-own-shelter tables (delta).
  2. Encode a joint configuration as one integer: robot k's local
     position in bit field k (mixed radix; the input's components are
     uniformly sized, which is asserted).
  3. Level-synchronous BFS over configurations.  When the full product
     space is too large, run it iteratively with an upper bound UB:
     skip successors whose depth + h exceeds UB, where
     h = max_k delta_k is an admissible heuristic (each instruction
     changes one robot's component-distance by at most 1).  A completed
     pruned run proves no word of length <= UB exists; the first UB at
     which the goal is found yields the optimum.  UBs start at the
     lower bound max_k delta_k(start_k) and increase by 1.

Self-test parses the official example (grids from the part-one article,
stated per-region answers from the part-two article) from the locally
cached puzzle page (cache/ is git-ignored; no official content is stored
in this file).
"""
from collections import deque
from pathlib import Path
import html as html_mod
import re
import sys
import time

ROOT = Path(__file__).resolve().parent.parent

DIRS = (("U", -1, 0), ("D", 1, 0), ("L", 0, -1), ("R", 0, 1))

# Plain (unpruned) BFS is used when the product space is at most this
# many configurations; larger spaces get the pruned upper-bound ladder.
PLAIN_CAP = 50_000_000
MAX_STATES = 20_000_000      # safety cap for any single BFS run
TIME_BUDGET = 50.0           # seconds of search across the whole run
LADDER_MAX = 1000            # safety cap on upper-bound ladder steps


def parse_regions(text):
    """Split puzzle text into regions on blank lines."""
    regions = []
    for chunk in re.split(r"\n\s*\n", text.strip()):
        lines = [l for l in chunk.splitlines() if l.strip()]
        if lines:
            regions.append(lines)
    return regions


def find_component(grid, start):
    rows, cols = len(grid), len(grid[0])
    seen = {start}
    q = deque([start])
    while q:
        r, c = q.popleft()
        for _, dr, dc in DIRS:
            nb = (r + dr, c + dc)
            if (0 <= nb[0] < rows and 0 <= nb[1] < cols
                    and grid[nb[0]][nb[1]] != "#" and nb not in seen):
                seen.add(nb)
                q.append(nb)
    return seen


def region_minimum(grid, t_start):
    """Fewest broadcast instructions putting every robot on a shelter."""
    rows, cols = len(grid), len(grid[0])
    robots = [(r, c) for r, row in enumerate(grid)
              for c, ch in enumerate(row) if ch == "@"]
    shelters = {(r, c) for r, row in enumerate(grid)
                for c, ch in enumerate(row) if ch == "S"}
    n = len(robots)

    comps = [find_component(grid, pos) for pos in robots]
    seen_tiles = set()
    for comp in comps:
        assert not (comp & seen_tiles), "robot components overlap"
        seen_tiles |= comp
    sizes = {len(c) for c in comps}
    assert len(sizes) == 1, f"component sizes not uniform: {sizes}"
    base = sizes.pop()
    bits = max(1, (base - 1).bit_length())
    shifts = [k * bits for k in range(n)]
    field = (1 << bits) - 1

    comp_pos = {}
    comp_list = []
    for k, comp in enumerate(comps):
        tiles = sorted(comp)
        comp_list.append(tiles)
        for j, t in enumerate(tiles):
            comp_pos[(k, t)] = j

    # trans[di][k * base + p] -> next local position of robot k
    trans = []
    for _, dr, dc in DIRS:
        flat = []
        for k in range(n):
            for (r, c) in comp_list[k]:
                nr, nc = r + dr, c + dc
                if (0 <= nr < rows and 0 <= nc < cols
                        and grid[nr][nc] != "#"):
                    flat.append(comp_pos[(k, (nr, nc))])
                else:
                    flat.append(comp_pos[(k, (r, c))])
        trans.append(flat)

    # delta[k * base + p] = in-component distance from p to own shelter
    delta = []
    start = 0
    goal = 0
    for k, pos in enumerate(robots):
        comp = comps[k]
        shel = [t for t in comp_list[k] if t in shelters]
        assert len(shel) == 1, f"robot {k}: {len(shel)} shelters in component"
        dist = {comp_pos[(k, shel[0])]: 0}
        q = deque([shel[0]])
        while q:
            cur = q.popleft()
            r, c = cur
            for _, dr, dc in DIRS:
                nb = (r + dr, c + dc)
                if nb in comp and comp_pos[(k, nb)] not in dist:
                    dist[comp_pos[(k, nb)]] = dist[comp_pos[(k, cur)]] + 1
                    q.append(nb)
        assert len(dist) == base, "delta table incomplete"
        delta.extend(dist[p] for p in range(base))
        start += comp_pos[(k, pos)] << shifts[k]
        goal += comp_pos[(k, shel[0])] << shifts[k]

    lower_bound = 0
    for k in range(n):
        p = (start >> shifts[k]) & field
        lower_bound = max(lower_bound, delta[k * base + p])

    def bfs(ub):
        """Depth of the first goal configuration found, or None.

        ub > 0 prunes successors with depth + h > ub (h = max delta),
        which keeps every state on a path to a goal within ub steps.
        """
        seen = {start}
        frontier = [start]
        depth = 0
        while frontier:
            if len(seen) > MAX_STATES:
                raise RuntimeError("state cap exceeded")
            if time.time() - t_start > TIME_BUDGET:
                raise RuntimeError("time budget exceeded")
            nxt = []
            for state in frontier:
                for di in range(4):
                    t = trans[di]
                    ns = 0
                    x = state
                    h = 0
                    for k in range(n):
                        p = x & field
                        np_ = t[k * base + p]
                        ns |= np_ << shifts[k]
                        if ub:
                            d = delta[k * base + np_]
                            if d > h:
                                h = d
                        x >>= bits
                    if ns == goal:
                        return depth + 1
                    if ub and depth + 1 + h > ub:
                        continue
                    if ns not in seen:
                        seen.add(ns)
                        nxt.append(ns)
            frontier = nxt
            depth += 1
        return None

    if base ** n <= PLAIN_CAP:
        result = bfs(0)
        assert result is not None, "no solution within the product space"
        return result

    ub = lower_bound
    for _ in range(LADDER_MAX):
        result = bfs(ub)
        if result is not None:
            return result  # optimal: no shorter word survives pruning
        ub += 1
    raise RuntimeError("upper-bound ladder runaway")


def example_from_cache():
    """Return (regions, stated_per_region) or None if cache unavailable."""
    page = ROOT / "cache" / "pages" / "day10.html"
    if not page.exists():
        return None
    body = page.read_text()
    arts = re.findall(r'<article class="day-desc">(.*?)</article>', body, re.S)
    if len(arts) < 2:
        return None
    code = re.search(r"<pre><code>(.*?)</code></pre>", arts[0], re.S)
    if not code:
        return None
    example = html_mod.unescape(re.sub(r"<[^>]+>", "", code.group(1)))
    regions = parse_regions(example)
    plain = html_mod.unescape(re.sub(r"<[^>]+>", " ", arts[1]))
    plain = re.sub(r"\s+", " ", plain)
    stated = [int(a or b) for a, b in re.findall(
        r"after only (\d+) instructions|in shelters is (\d+)", plain)]
    if len(stated) != len(regions):
        return None
    return regions, stated


def main() -> int:
    t_start = time.time()
    ex = example_from_cache()
    if ex is None:
        print("warning: cached puzzle page unavailable; "
              "skipping example test", file=sys.stderr)
    else:
        regions, stated = ex
        got = [region_minimum(reg, t_start) for reg in regions]
        assert got == stated, f"example: got {got}, stated {stated}"
        product = 1
        for g in got:
            product *= g
        print(f"example: per-region {got}, product {product} PASS")

    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        regions = parse_regions(data)
        product = 1
        for reg in regions:
            product *= region_minimum(reg, t_start)
        print(product)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
