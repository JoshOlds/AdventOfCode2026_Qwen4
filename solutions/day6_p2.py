#!/usr/bin/env python3
"""Day 6 (Obscured Airfield), part 2 — AI-generated solution.

The light grid from part 1 is a perfect square lattice ("directly
connected lights are all the same distance apart, wires form squares").
Lights with IDs 1, 2, 3 are pinned to three given coordinates after an
unknown rotation/flip of the whole grid; find the coordinates of a
queried light ID.

Math:
  Coordinates are an affine similarity of grid positions:
      P(id) = M * g(id) + t
  where g(id) = (row, col) in any valid grid reconstruction and M is a
  conformal matrix (rotation/flip/scale — orthogonal equal-length
  columns). With the three pinned lights:
      M * (g2 - g1) = P2 - P1
      M * (g3 - g1) = P3 - P1
  which determines M exactly (two 2x2 systems, one per matrix row),
  then t = P1 - M * g1.

  Orientation-invariance: any two valid reconstructions of the same grid
  graph differ by a dihedral symmetry (rotation/flip/transpose) of the
  square lattice, and any such symmetry is absorbed by M — so the final
  coordinates do not depend on the reconstruction's arbitrary orientation
  or on the (row,col) vs (col,row) convention.

Verification built into this solver:
  - Self-test: the official part-2 example (pinned lights and the stated
    resulting coordinates for one light) must reproduce exactly.
  - M's columns are orthogonal and equal length (a square-lattice
    similarity, i.e. the puzzle's promise holds).
  - The three pinned lights land exactly on their given coordinates.
  - Every light gets integer coordinates.
  - Every wire-connected pair is exactly one lattice spacing apart.

All official example/anchor values are parsed at runtime from the locally
cached puzzle page (cache/ is git-ignored); no official content is stored
in this tracked file. Grid reconstruction is imported from the part-1
solver (same directory).
"""
from fractions import Fraction
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from day6_p1 import parse_manual, reconstruct_grid  # noqa: E402


def solve_placement(gpos, targets):
    """Exact similarity M and translation t pinning targets to gpos."""
    (r1, c1), (r2, c2), (r3, c3) = gpos[1], gpos[2], gpos[3]
    (x1, y1), (x2, y2), (x3, y3) = targets[1], targets[2], targets[3]
    ar, ac = r2 - r1, c2 - c1
    br, bc = r3 - r1, c3 - c1
    ax, ay = x2 - x1, y2 - y1
    bx, by = x3 - x1, y3 - y1
    D = Fraction(ar * bc - ac * br)
    assert D != 0, "pinned lights are collinear in the grid"
    m00 = Fraction(ax * bc - ac * bx) / D
    m01 = Fraction(ar * bx - ax * br) / D
    m10 = Fraction(ay * bc - ac * by) / D
    m11 = Fraction(ar * by - ay * br) / D
    t = (x1 - (m00 * r1 + m01 * c1), y1 - (m10 * r1 + m11 * c1))
    return ((m00, m01), (m10, m11)), t


def apply(M, t, g):
    (m00, m01), (m10, m11) = M
    return (m00 * g[0] + m01 * g[1] + t[0],
            m10 * g[0] + m11 * g[1] + t[1])


def check_similarity(M):
    """M must be conformal: orthogonal, equal-length columns."""
    (m00, m01), (m10, m11) = M
    col1 = m00 ** 2 + m10 ** 2
    col2 = m01 ** 2 + m11 ** 2
    dot = m00 * m01 + m10 * m11
    assert col1 == col2 and dot == 0, "M is not a square-lattice similarity"
    return col1  # squared lattice spacing


def part2_from_cache():
    """Parse part-2 data: example (manual in page, pins, expected result)
    and the real anchor pins + queried ID. Returns a dict or None."""
    page = ROOT / "cache" / "pages" / "day6.html"
    if not page.exists():
        return None
    body = page.read_text()
    articles = re.findall(r'<article class="day-desc">(.*?)</article>',
                          body, re.S)
    if len(articles) < 2:
        return None
    # Example manual is the first code block of the page (part 1 article).
    m = re.search(r"<pre><code>(.*?)</code></pre>", articles[0], re.S)
    if not m:
        return None
    manual = [ln for ln in html_mod.unescape(m.group(1)).strip("\n").split("\n")
              if ln.strip()]
    p2 = html_mod.unescape(re.sub(r"<[^>]+>", "", articles[-1]))

    # Real pins: "The light with ID 1 goes at coordinates 47,30."
    real_pins = {}
    for lid, x, y in re.findall(
            r"light with ID (\d+) goes at coordinates (\d+),(\d+)", p2):
        real_pins[int(lid)] = (int(x), int(y))
    # Example pins: "place the light with ID 1 at 11,20, ..."
    ex_pins = {}
    for lid, x, y in re.findall(r"light with ID (\d+) at (\d+),(\d+)", p2):
        ex_pins[int(lid)] = (int(x), int(y))
    # Example expected result: "the light with ID 7 would end up at
    # coordinates 12,22"
    em = re.search(r"light with ID (\d+) would end up at coordinates "
                   r"\**(\d+),(\d+)\**", p2)
    expected = (int(em.group(2)), int(em.group(3))) if em else None
    ex_id = int(em.group(1)) if em else None
    # Queried ID: "what are the coordinates of the light with ID 2026?"
    qm = re.search(r"coordinates of the light with ID (\d+)", p2)
    query = int(qm.group(1)) if qm else None

    if set(real_pins) != {1, 2, 3} or query is None:
        return None
    return {"manual": manual, "ex_pins": ex_pins, "ex_id": ex_id,
            "expected": expected, "real_pins": real_pins, "query": query}


def place_and_verify(manual_lines, pins, rows_expected=None):
    """Reconstruct, solve placement, verify; return coords dict + query-ready."""
    adj = parse_manual(manual_lines)
    rows = reconstruct_grid(adj)
    s = len(rows)
    gpos = {rows[r][c]: (r, c) for r in range(s) for c in range(s)}
    assert set(pins) <= set(gpos), "pinned lights not in grid"
    M, t = solve_placement(gpos, pins)
    spacing2 = check_similarity(M)
    coords = {lid: apply(M, t, g) for lid, g in gpos.items()}
    # Targets reproduce exactly.
    for lid, target in pins.items():
        got = apply(M, t, gpos[lid])
        assert got == (target[0], target[1]), f"pin {lid}: {got} != {target}"
    # Integer coordinates everywhere.
    for lid, (x, y) in coords.items():
        assert x.denominator == 1 and y.denominator == 1, f"non-integer {lid}"
    # Uniform spacing for every wire connection.
    for r in range(s):
        for c in range(s):
            x = rows[r][c]
            for rr, cc in ((r + 1, c), (r, c + 1)):
                if rr < s and cc < s:
                    y = rows[rr][cc]
                    dx = coords[x][0] - coords[y][0]
                    dy = coords[x][1] - coords[y][1]
                    assert dx * dx + dy * dy == spacing2, \
                        f"non-uniform spacing {x}-{y}"
    return coords, gpos, rows


def main() -> int:
    data = part2_from_cache()
    if data is None:
        print("error: part-2 page data unavailable from cache; "
              "run `python3 aoc.py day 6` first", file=sys.stderr)
        return 1

    # Self-test on the official example (if fully parsed).
    if data["expected"] is not None and set(data["ex_pins"]) == {1, 2, 3}:
        coords, _, _ = place_and_verify(data["manual"], data["ex_pins"])
        got = coords[data["ex_id"]]
        assert (got[0], got[1]) == data["expected"], \
            f"example: got ({got[0]},{got[1]}), stated {data['expected']}"
        print(f"example: light {data['ex_id']} -> "
              f"({got[0]},{got[1]}) (stated {data['expected']}) PASS")
    else:
        print("warning: example pins/result not fully parsed; "
              "skipping example test", file=sys.stderr)

    # Real input.
    if len(sys.argv) > 1:
        lines = (ROOT / "inputs" / sys.argv[1]).read_text().splitlines()
    else:
        lines = open(ROOT / "inputs" / "day6.txt").read().splitlines()
    coords, gpos, rows = place_and_verify(lines, data["real_pins"])
    q = data["query"]
    assert q in coords, f"queried light {q} not in grid"
    x, y = coords[q]
    print(f"{int(x)},{int(y)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
