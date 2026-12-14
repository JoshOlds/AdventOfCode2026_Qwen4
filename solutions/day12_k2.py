"""Day 12 k=2 solver: memory-optimized room-grid Dijkstra.

AI-generated, local experiment (Advent of Code 2026 Day 12).

Model (verified): the wall-map shortest path equals a Dijkstra over
(room_row, room_col, doorway) states on the room grid (the name map):
  * interior: doorway->doorway within a room, weight = precomputed interior
    distance (skipped if different interior components),
  * crossing: doorway->facing doorway of adjacent room, weight 1.
Start: W doorway of any room in column 0 (cost 0). Goal: E doorway of any
room in the last column.

k=2 room grid is 6859x6859 -> 188,183,524 (room,doorway) states.
  * dist: array('i') 4 bytes/state = 753 MB (max dist << 2^31).
  * heap: packed ints (dist<<32)|node, lazy deletion via dist check.
  * room grid flattened to array('B') type indices; per-type interior
    transition lists precomputed.
Early termination at first settled goal state.

Validation: k=0 -> 1220, k=1 -> 37550 through the same code path.
Run under: (ulimit -v 4194304; timeout --kill-after=5s 60s python3 ...)
"""
from __future__ import annotations

import heapq
import sys
import time
from array import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from day12_lib import parse_input_file, doorway_table, name_map

DOORS = ('N', 'S', 'W', 'E')
INF = (1 << 31) - 1


def build_transitions(rooms):
    """room char -> list over doors of list of (dj, weight) interior moves."""
    trans = {}
    for name, (_, wall) in rooms.items():
        _, dt = doorway_table(wall)
        row = []
        for di in range(4):
            lst = []
            for dj in range(4):
                if di == dj:
                    continue
                w = dt[(DOORS[di], DOORS[dj])]
                if w is not None:
                    lst.append((dj, w))
            row.append(lst)
        trans[name] = row
    return trans


def flatten(nm, tbl):
    """Room grid (list of row strings) -> bytearray of type indices via translate."""
    S = len(nm)
    buf = bytearray(S * S)
    for i, row in enumerate(nm):
        buf[i * S:(i + 1) * S] = row.encode('ascii').translate(tbl)
    return buf


def solve_grid(flat, int_trans, S, deadline=None, complete=False):
    """Dijkstra over packed (room,doorway) states. Returns (ans, stats).

    If complete=False, returns at the first settled goal state (E doorway of
    the last column). If complete=True, runs to heap exhaustion and reports
    the minimum distance over ALL goal states (confirms early termination).
    """
    NS = S * S * 4
    dist = array('i', [INF]) * NS
    heappush = heapq.heappush
    heappop = heapq.heappop
    heap = []
    for r in range(S):
        node = (r * S) * 4 + 2  # W doorway of column 0
        dist[node] = 0
        heap.append(node)
    heapq.heapify(heap)
    settled = 0
    pops = 0
    peak_heap = 0
    best_goal = INF
    t0 = time.time()
    while heap:
        item = heappop(heap)
        pops += 1
        hl = len(heap)
        if hl > peak_heap:
            peak_heap = hl
        cst = item >> 32
        node = item & 0xFFFFFFFF
        if dist[node] < cst:
            continue
        state = node >> 2
        door = node & 3
        if door == 3:
            r, c = divmod(state, S)
            if c == S - 1:
                if cst < best_goal:
                    best_goal = cst
                if not complete:
                    return cst, {'settled': settled, 'pops': pops,
                                 'peak_heap': peak_heap, 'time': time.time() - t0}
            else:
                # crossing east
                nn = (state + 1) * 4 + 2
                nc = cst + 1
                if nc < dist[nn]:
                    dist[nn] = nc
                    heappush(heap, (nc << 32) | nn)
        elif door == 2:
            r, c = divmod(state, S)
            if c > 0:
                nn = (state - 1) * 4 + 3
                nc = cst + 1
                if nc < dist[nn]:
                    dist[nn] = nc
                    heappush(heap, (nc << 32) | nn)
        settled += 1
        if deadline is not None and (pops & 65535) == 0 and time.time() > deadline:
            return None, {'settled': settled, 'pops': pops,
                          'peak_heap': peak_heap, 'time': time.time() - t0,
                          'timeout': True, 'best_goal': best_goal}
        t = flat[state]
        # interior doorway moves (weight = precomputed distance)
        for dj, w in int_trans[t][door]:
            nn = (state << 2) | dj
            nc = cst + w
            if nc < dist[nn]:
                dist[nn] = nc
                heappush(heap, (nc << 32) | nn)
        # vertical crossings (weight 1)
        if door == 0:
            if state >= S:  # r > 0
                nn = (state - S) * 4 + 1
                nc = cst + 1
                if nc < dist[nn]:
                    dist[nn] = nc
                    heappush(heap, (nc << 32) | nn)
        elif door == 1:
            if state + S < S * S:  # r < S-1
                nn = (state + S) * 4 + 0
                nc = cst + 1
                if nc < dist[nn]:
                    dist[nn] = nc
                    heappush(heap, (nc << 32) | nn)
    if complete:
        return (best_goal if best_goal < INF else None), {
            'settled': settled, 'pops': pops, 'peak_heap': peak_heap,
            'time': time.time() - t0, 'complete': True}
    return None, {'settled': settled, 'pops': pops,
                  'peak_heap': peak_heap, 'time': time.time() - t0}


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else 'validate'
    rooms = parse_input_file(Path('inputs/day12.txt'))
    trans = build_transitions(rooms)
    names = sorted(rooms)
    types = {ch: i for i, ch in enumerate(names)}
    tbl = bytes.maketrans(''.join(names).encode('ascii'),
                          bytes(range(len(names))))
    int_trans = [trans[ch] for ch in names]

    if which == 'validate':
        for k, expect in ((0, 1220), (1, 37550)):
            nm = name_map(rooms, 'T', k)
            flat = flatten(nm, tbl)
            t0 = time.time()
            ans, stats = solve_grid(flat, int_trans, len(nm))
            print(f"k={k}: ans={ans} expected={expect} match={ans == expect} "
                  f"settled={stats['settled']} pops={stats['pops']} "
                  f"peak_heap={stats['peak_heap']} time={stats['time']:.1f}s")
    elif which == 'k2':
        t_start = time.time()
        nm = name_map(rooms, 'T', 2)
        S = len(nm)
        print(f"name map: {S}x{len(nm[0])} built in {time.time()-t_start:.1f}s",
              flush=True)
        t0 = time.time()
        flat = flatten(nm, tbl)
        print(f"flattened in {time.time()-t0:.1f}s", flush=True)
        del nm
        ans, stats = solve_grid(flat, int_trans, S, deadline=t_start + 52)
        print(f"k=2: ans={ans} stats={stats}", flush=True)
    elif which == 'k2complete':
        t_start = time.time()
        nm = name_map(rooms, 'T', 2)
        S = len(nm)
        flat = flatten(nm, tbl)
        del nm
        print(f"running to completion (S={S})...", flush=True)
        ans, stats = solve_grid(flat, int_trans, S, deadline=t_start + 52,
                                complete=True)
        print(f"k=2 complete: min-goal-dist={ans} stats={stats}", flush=True)


if __name__ == '__main__':
    main()