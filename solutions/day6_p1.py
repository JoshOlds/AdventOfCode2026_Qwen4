#!/usr/bin/env python3
"""Day 6 (Obscured Airfield), part 1 — AI-generated solution.

Reconstruct a square grid of lights from an instruction manual of wire
connections (each line: "ID-neighbor,neighbor,...", undirected), then
return the ID of the light exactly in the middle.

Reconstruction:
  The graph is a full S x S grid graph (verified: N = S^2 lights; degree
  distribution exactly 4 corners (deg 2), 4(S-2) edge lights (deg 3),
  (S-2)^2 interior lights (deg 4); edge count 2*S*(S-1)).

  1. Pick a corner c0 (degree 2); its two neighbors n1, n2.
  2. Walk A: from c0 through n1, going straight until the far corner —
     this is one full grid row (R0). Walking "straight" at a light x
     arrived-from p: among neighbors(x) \\ {p}, the straight-ahead one is
     the unique candidate sharing exactly ONE common neighbor with p
     (namely x itself); the perpendicular candidate shares two. If no
     candidate shares one, the walk has reached the row end.
  3. Walk B: from c0 through n2, likewise — one full grid column (C0).
  4. Row k (k >= 1) starts at C0[k]; its first step is the unique
     neighbor of C0[k] not in C0; then continue straight with the same
     rule until the row end.
  5. The reconstruction is valid up to reflection/transpose, and the
     middle light is invariant under those, so no orientation choice
     matters.

Verification (built into this solver):
  - degree distribution and edge count match a full grid;
  - S rows of exactly S lights, every light placed exactly once;
  - for every placed light, its graph neighbors equal EXACTLY its
    orthogonal in-grid neighbors (a complete adjacency check).

Self-tests parse the official example manual from the locally cached
puzzle page (cache/ is git-ignored; no official content is stored in this
tracked file). The example's stated middle ID is parsed from the prose.
"""
from collections import Counter
from math import isqrt
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent


def parse_manual(lines):
    """Parse manual lines into an adjacency dict {id: set(ids)}."""
    adj = {}
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        head, rest = ln.split("-")
        h = int(head)
        adj.setdefault(h, set())
        for nb in rest.split(","):
            n = int(nb)
            adj[h].add(n)
            adj.setdefault(n, set()).add(h)
    return adj


def walk_straight(adj, start, first):
    """Walk a straight line from start through first.

    Returns the list of lights on the line (including start and first).
    Uses the common-neighbor rule to pick the straight-ahead candidate:
    among neighbors(x) \\ {p}, the straight-ahead light is the unique
    candidate sharing exactly one common neighbor with p (x itself);
    perpendicular candidates share two. No such candidate => row end.
    """
    line = [start, first]
    while True:
        x, p = line[-1], line[-2]
        cands = adj[x] - {p}
        straight = [c for c in cands if len(adj[c] & adj[p]) == 1]
        assert len(straight) <= 1, f"ambiguous straight-ahead at {x}"
        if not straight:
            return line
        line.append(straight[0])


def reconstruct_grid(adj):
    """Reconstruct the S x S grid; returns list of rows (each a list of IDs)."""
    n = len(adj)
    s = isqrt(n)
    assert s * s == n, f"{n} lights do not form a square grid"

    # Verify full-grid degree distribution.
    deg = Counter(len(v) for v in adj.values())
    if s >= 3:
        assert deg[2] == 4 and deg[3] == 4 * (s - 2) and deg[4] == (s - 2) ** 2, \
            f"degree distribution {dict(deg)} is not a full {s}x{s} grid"
    assert sum(len(v) for v in adj.values()) // 2 == 2 * s * (s - 1), \
        "edge count does not match a full grid"

    corners = [x for x in adj if len(adj[x]) == 2]
    assert len(corners) == 4, f"expected 4 corners, found {len(corners)}"
    c0 = min(corners)
    n1, n2 = sorted(adj[c0])

    # Walk A (row 0) and Walk B (column 0).
    r0 = walk_straight(adj, c0, n1)
    c0line = walk_straight(adj, c0, n2)
    assert len(r0) == s and len(c0line) == s, "boundary walks not full length"

    rows = [r0]
    for k in range(1, s):
        start = c0line[k]
        # First step: unique neighbor not on column 0.
        col_set = set(c0line)
        firsts = adj[start] - col_set
        assert len(firsts) == 1, f"row {k}: ambiguous first step"
        row = walk_straight(adj, start, next(iter(firsts)))
        assert len(row) == s, f"row {k}: length {len(row)} != {s}"
        rows.append(row)

    # Full verification: placement and exact adjacency.
    flat = [x for row in rows for x in row]
    assert sorted(flat) == sorted(adj), "lights placed inconsistently"
    for r in range(s):
        for c in range(s):
            x = rows[r][c]
            expect = set()
            if r > 0:
                expect.add(rows[r - 1][c])
            if r < s - 1:
                expect.add(rows[r + 1][c])
            if c > 0:
                expect.add(rows[r][c - 1])
            if c < s - 1:
                expect.add(rows[r][c + 1])
            assert adj[x] == expect, \
                f"adjacency mismatch at ({r},{c}) id {x}: " \
                f"{sorted(adj[x])} != {sorted(expect)}"
    return rows


def middle_id(lines):
    adj = parse_manual(lines)
    rows = reconstruct_grid(adj)
    s = len(rows)
    return rows[(s - 1) // 2][(s - 1) // 2], s


def example_from_cache():
    """Return (example_manual_lines, stated_middle_id) from the cached page."""
    page = ROOT / "cache" / "pages" / "day6.html"
    if not page.exists():
        return None
    body = page.read_text()
    m = re.search(r"<pre><code>(.*?)</code></pre>", body, re.S)
    if not m:
        return None
    manual = [ln for ln in html_mod.unescape(m.group(1)).strip("\n").split("\n")
              if ln.strip()]
    plain = html_mod.unescape(re.sub(r"<[^>]+>", "", body))
    tm = re.search(r"middle of the grid is\s+\**(\d+)\**", plain)
    stated = int(tm.group(1)) if tm else None
    return manual, stated


def main() -> int:
    ex = example_from_cache()
    if ex is None:
        print("warning: cached puzzle page unavailable; skipping example test",
              file=sys.stderr)
    else:
        manual, stated = ex
        mid, s = middle_id(manual)
        if stated is not None:
            assert mid == stated, f"example: got {mid}, stated {stated}"
            print(f"example: {s}x{s} grid -> middle {mid} (stated {stated}) PASS")
        else:
            print(f"example: {s}x{s} grid -> middle {mid} (stated not parsed)")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        mid, s = middle_id(data.splitlines())
        print(mid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
