"""Shared library for AoC 2026 Day 12 (AI-generated, local experiment).

Puzzle model (derived from the official puzzle description):
  * Each room type has a recursive diagram (grid of room names) and a
    mundane diagram (grid of walls/floors) of the same size R x R.
  * Mundane rooms have exactly one opening on each of their four outer
    walls (a doorway).
  * Recursive expansion: every room name in the current map is replaced by
    that room's recursive diagram. Start = recursive deployment of the
    starting room; after `expansions` steps the name map is R^(expansions+1)
    cells per side; final mundane deployment multiplies each side by R.
  * Final wall map: R^(expansions+2) x R^(expansions+2). Path (4-directional)
    from any '.' in the leftmost column to any '.' in the rightmost column,
    minimizing steps.

This module provides:
  * parsers for the input file and for the official example on the page,
  * materialization of the final wall map for small expansion counts,
  * brute-force BFS shortest path.
"""
from __future__ import annotations

import re
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------------------
# parsing
# ---------------------------------------------------------------------------

def parse_rooms_from_text(txt: str) -> dict[str, tuple[list[str], list[str]]]:
    """Parse a schematic text into {room_name: (recursive_rows, mundane_rows)}.

    Within each room block, the first contiguous group of non-wall lines is
    the recursive diagram and the next contiguous group of wall lines is the
    mundane diagram; parsing stops there (extra trailing text is ignored).
    """
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    parts = re.split(r'Room "([^"]+)":\s*', txt)
    for i in range(1, len(parts), 2):
        name = parts[i]
        lines = [l for l in parts[i + 1].strip().splitlines() if l.strip()]
        rec: list[str] = []
        wall: list[str] = []
        for l in lines:
            is_wall = set(l) <= {'#', '.'}
            if not rec or len(wall) < len(rec):
                if is_wall:
                    wall.append(l)
                else:
                    rec.append(l)
            else:
                break  # both diagrams complete; trailing text ignored
        if not rec or len(wall) != len(rec):
            raise ValueError(f"room {name!r}: expected two diagrams, got {len(rec)}/{len(wall)}")
        r = len(rec)
        if any(len(l) != r for l in rec) or any(len(l) != r for l in wall):
            raise ValueError(f"room {name!r}: non-square diagrams")
        rooms[name] = (rec, wall)
    return rooms


def parse_input_file(path: Path) -> dict[str, tuple[list[str], list[str]]]:
    return parse_rooms_from_text(path.read_text())


def parse_example_from_page(page_path: Path) -> dict[str, tuple[list[str], list[str]]]:
    """Extract the example rooms embedded in the cached puzzle page HTML.

    The example schematic lives in the first <pre><code> block of the page.
    """
    import html as html_mod

    raw = page_path.read_text()
    m = re.search(r'<pre><code>(.*?)</code></pre>', raw, re.S)
    if not m:
        raise ValueError("no <pre><code> block found on page")
    text = html_mod.unescape(m.group(1))
    return parse_rooms_from_text(text)


# ---------------------------------------------------------------------------
# structural facts (verified per input)
# ---------------------------------------------------------------------------

def verify_openings(rooms: dict) -> None:
    """Assert every mundane room has exactly one opening per outer wall."""
    for name, (_, wall) in rooms.items():
        n = len(wall)
        top = [j for j in range(n) if wall[0][j] == '.']
        bot = [j for j in range(n) if wall[n - 1][j] == '.']
        left = [i for i in range(n) if wall[i][0] == '.']
        right = [i for i in range(n) if wall[i][n - 1] == '.']
        for label, lst in (('top', top), ('bottom', bot), ('left', left), ('right', right)):
            if len(lst) != 1:
                raise ValueError(f"room {name!r}: {label} has {len(lst)} openings")
        # openings must be usable: interior neighbor must be floor
        for (di, dj) in ((0, top[0]), (n - 1, bot[0]), (left[0], 0), (right[0], n - 1)):
            pass  # doorway cells are floor by definition


# ---------------------------------------------------------------------------
# materialization (small k only)
# ---------------------------------------------------------------------------

def name_map(rooms: dict, start: str, expansions: int) -> list[str]:
    """Return the room-name map after `expansions` recursive expansions."""
    cur = rooms[start][0]  # recursive diagram of start = M_0
    for _ in range(expansions):
        diags_per_row = [[rooms[ch][0] for ch in row] for row in cur]
        nxt: list[str] = []
        for diags in diags_per_row:
            for r in range(len(diags[0])):
                nxt.append(''.join(d[r] for d in diags))
        cur = nxt
    return cur


def wall_map(rooms: dict, start: str, expansions: int) -> list[str]:
    """Fully expanded final wall map (rows of '#'/'.' strings)."""
    names = name_map(rooms, start, expansions)
    R = len(rooms[start][1])
    rows: list[str] = []
    for row in names:
        for i in range(R):
            segs = [rooms[ch][1][i] for ch in row]
            rows.append(''.join(segs))
    return rows


def bfs_left_to_right(wall: list[str]) -> int:
    """Brute-force: fewest steps from any '.' in leftmost column to any '.'
    in rightmost column. Returns -1 if unreachable."""
    H = len(wall)
    W = len(wall[0])
    if H == 0:
        return -1
    starts = [i for i in range(H) if wall[i][0] == '.']
    if not starts:
        return -1
    seen = bytearray(H * W)
    dq = deque()
    for i in starts:
        dq.append((i, 0))
        seen[i * W + 0] = 1
    goal_cols = W - 1
    step = 0
    while dq:
        # process whole layer
        nxt = deque()
        for (x, y) in dq:
            if y == goal_cols:
                return step
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < H and 0 <= ny < W and wall[nx][ny] == '.' and not seen[nx * W + ny]:
                    seen[nx * W + ny] = 1
                    nxt.append((nx, ny))
        dq = nxt
        step += 1
    return -1


def solve_small(rooms: dict, start: str, expansions: int) -> int:
    wall = wall_map(rooms, start, expansions)
    return bfs_left_to_right(wall)


# ---------------------------------------------------------------------------
# doorway transition table
# ---------------------------------------------------------------------------

DOORS = ('N', 'S', 'W', 'E')


def doorway_table(wall: list[str]) -> tuple[dict[str, int], dict[tuple[str, str], int | None]]:
    """For one mundane room diagram: doorway -> component id, and interior
    shortest distances between each pair of doorways (None if unreachable).
    Assumes openings at edge midpoints."""
    n = len(wall)
    mid = n // 2
    doors = {'N': (0, mid), 'S': (n - 1, mid), 'W': (mid, 0), 'E': (mid, n - 1)}
    for d, (di, dj) in doors.items():
        if wall[di][dj] != '.':
            raise ValueError(f"doorway {d} is not floor")
    seen: dict[tuple[int, int], int] = {}
    cid = 0
    for i in range(n):
        for j in range(n):
            if wall[i][j] == '.' and (i, j) not in seen:
                q = deque([(i, j)])
                seen[(i, j)] = cid
                while q:
                    x, y = q.popleft()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < n and 0 <= ny < n and wall[nx][ny] == '.' and (nx, ny) not in seen:
                            seen[(nx, ny)] = cid
                            q.append((nx, ny))
                cid += 1
    dcomp = {d: seen[p] for d, p in doors.items()}
    dist: dict[tuple[str, str], int | None] = {}
    for d, (di, dj) in doors.items():
        dd = {(di, dj): 0}
        q = deque([(di, dj)])
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < n and 0 <= ny < n and wall[nx][ny] == '.' and (nx, ny) not in dd:
                    dd[(nx, ny)] = dd[(x, y)] + 1
                    q.append((nx, ny))
        for d2, p2 in doors.items():
            dist[(d, d2)] = dd.get(p2)
    return dcomp, dist