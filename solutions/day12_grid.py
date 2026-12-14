"""Exact room-grid Dijkstra solver for Day 12 (small k only).

The final wall map is a grid of R x R room instances. Every room-room
adjacency is open at edge-midpoint doorways (verified). A shortest wall path
maps exactly onto a walk over (room, doorway) states:
  * interior: doorway -> doorway within a room, weight = interior distance
    (None if different interior components),
  * crossing: doorway -> adjacent room's facing doorway, weight 1.
Start: any W doorway of room-column 0 (cost 0). Goal: any E doorway of the
last room-column. Dijkstra on 4*S^2 states gives the exact answer.

Feasible for S = R^(expansions+1) up to a few thousand (k=0,1 for R=19).
"""
from __future__ import annotations

import heapq
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from day12_lib import (parse_example_from_page, parse_input_file, doorway_table,
                       wall_map, bfs_left_to_right, name_map)

DOORS = ('N', 'S', 'W', 'E')
INF = float('inf')


def build_room_data(rooms):
    out = {}
    for name, (_, wall) in rooms.items():
        _, dist = doorway_table(wall)
        out[name] = dist
    return out


def room_grid_dijkstra(nm, dist_tab, track=False):
    """nm[r][c] = room type. Returns exact shortest length (or None)."""
    S = len(nm)
    # state id = (r*S + c)*4 + door
    start_nodes = [(r * S + 0) * 4 + 2 for r in range(S)]  # W doorway, column 0
    heap = [(0, node) for node in start_nodes]
    heapq.heapify(heap)
    dist: dict[int, int] = {node: 0 for node in start_nodes}
    settled: set[int] = set()
    pred: dict[int, int] = {}
    goal_door = 3  # E
    while heap:
        cst, node = heapq.heappop(heap)
        if node in settled:
            continue
        settled.add(node)
        state, door = divmod(node, 4)
        r, c = divmod(state, S)
        if door == goal_door and c == S - 1:
            if track:
                return cst, _reconstruct(pred, node, S)
            return cst
        t = nm[r][c]
        # interior doorway moves
        for di in range(4):
            if di == door:
                continue
            w = dist_tab[t][(DOORS[door], DOORS[di])]
            if w is None:
                continue
            nn = state * 4 + di
            nc = cst + w
            if nc < dist.get(nn, INF):
                dist[nn] = nc
                if track:
                    pred[nn] = node
                heapq.heappush(heap, (nc, nn))
        # vertical crossings
        if door == 0 and r > 0:
            nn = ((r - 1) * S + c) * 4 + 1
            nc = cst + 1
            if nc < dist.get(nn, INF):
                dist[nn] = nc
                if track:
                    pred[nn] = node
                heapq.heappush(heap, (nc, nn))
        if door == 1 and r < S - 1:
            nn = ((r + 1) * S + c) * 4 + 0
            nc = cst + 1
            if nc < dist.get(nn, INF):
                dist[nn] = nc
                if track:
                    pred[nn] = node
                heapq.heappush(heap, (nc, nn))
        # horizontal crossings
        if door == 3 and c < S - 1:
            nn = (r * S + c + 1) * 4 + 2
            nc = cst + 1
            if nc < dist.get(nn, INF):
                dist[nn] = nc
                if track:
                    pred[nn] = node
                heapq.heappush(heap, (nc, nn))
        if door == 2 and c > 0:
            nn = (r * S + c - 1) * 4 + 3
            nc = cst + 1
            if nc < dist.get(nn, INF):
                dist[nn] = nc
                if track:
                    pred[nn] = node
                heapq.heappush(heap, (nc, nn))
    return (None, None) if track else None


def _reconstruct(pred, node, S):
    path = [node]
    while node in pred:
        node = pred[node]
        path.append(node)
    path.reverse()
    out = []
    for nd in path:
        state, door = divmod(nd, 4)
        r, c = divmod(state, S)
        out.append((r, c, DOORS[door]))
    return out


def main():
    ex = parse_example_from_page(Path('cache/pages/day12.html'))
    ex_dist = build_room_data(ex)
    for k in (0, 1, 2, 3):
        nm = name_map(ex, 'T', k)
        t0 = time.time()
        ans = room_grid_dijkstra(nm, ex_dist)
        truth = bfs_left_to_right(wall_map(ex, 'T', k))
        print(f"example k={k}: grid-Dijkstra={ans} brute={truth} match={ans == truth} ({time.time()-t0:.1f}s)")

    real = parse_input_file(Path('inputs/day12.txt'))
    real_dist = build_room_data(real)
    nm1 = name_map(real, 'T', 1)
    t0 = time.time()
    ans, path = room_grid_dijkstra(nm1, real_dist, track=True)
    print(f"real k=1: grid-Dijkstra={ans} ({time.time()-t0:.1f}s), path states={len(path) if path else 0}")
    if path:
        # analyze: column sequence monotone?
        cols = [c for (_, c, _) in path]
        descents = sum(1 for i in range(1, len(cols)) if cols[i] < cols[i - 1])
        print("column descents (leftward moves):", descents)
        print("start:", path[0], "end:", path[-1])
        # room sequence compressed
        comp = []
        for st in path:
            key = (st[0], st[1])
            if not comp or comp[-1] != key:
                comp.append(key)
        print("rooms visited:", len(comp))
        print("first 30 rooms:", comp[:30])
        print("last 15 rooms:", comp[-15:])
        rows = [r for (r, _) in comp]
        print("row range:", min(rows), max(rows))


if __name__ == '__main__':
    main()