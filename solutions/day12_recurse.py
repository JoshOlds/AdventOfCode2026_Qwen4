"""Recursive solver for Day 12 (real input), exploiting level-independent
macro-trajectory structure.

Discovery (verified on k=0 and k=1):
  * The optimal left->right path always runs from the centre of the left edge
    to the centre of the right edge.
  * The "macro trajectory" through the 19x19 block grid is the SAME at every
    recursion level (k=0 room sequence == k=1 block sequence).
  * Which room types admit horizontal (H) / vertical (V) centre-to-centre
    passage is level-independent (H iff W-E doorway component; V iff N-S).

Define D[r][m][a][b] = fewest steps through Block(r, m)  (room r expanded m
times recursively, then mundane-deployed; side 19^(m+2) walls) from edge-centre
doorway a to edge-centre b, a,b in {L,R,T,B} (left/right/top/bottom centre).

  Base m=0: Block(r,0) is the r-deployment (19x19 rooms). D by grid Dijkstra.
  Step  m>=1: Block(r,m) is a 19x19 arrangement of Block(R_r[i][j], m-1)
    sub-blocks (each side 19^(m+1) walls). Sub-block interfaces are crossed at
    the centre doorway of the shared edge (verified at k=1). Build a state graph
    over (sub-block i, j, edge-centre a); within-sub-block cost = D[R_r[i][j]]
    [m-1][a][b]; crossing cost = 1. Dijkstra gives D[r][m][a][b].

Answer for k expansions = D['T'][k]['L']['R'].
"""
from __future__ import annotations

import heapq
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from day12_lib import parse_input_file, doorway_table
from day12_grid import build_room_data, DOORS

INF = float("inf")
EDGES = ("L", "R", "T", "B")  # edge-centre indices 0..3


def _edge_state(S: int, e: str) -> int:
    """State id of edge-centre doorway e on an SxS room grid."""
    mid = (S - 1) // 2
    if e == "L":
        return (mid * S + 0) * 4 + DOORS.index("W")
    if e == "R":
        return (mid * S + S - 1) * 4 + DOORS.index("E")
    if e == "T":
        return (0 * S + mid) * 4 + DOORS.index("N")
    return ((S - 1) * S + mid) * 4 + DOORS.index("S")


def _grid_dijkstra_multi(nm, dist_tab, sources):
    """Dijkstra from each source state; returns {source: {state: dist}} for
    distances to all states (we only read edge-centre targets)."""
    S = len(nm)
    out = {}
    for src in sources:
        heap = [(0, src)]
        dist = {src: 0}
        settled = set()
        while heap:
            cst, node = heapq.heappop(heap)
            if node in settled:
                continue
            settled.add(node)
            state, door = divmod(node, 4)
            r, c = divmod(state, S)
            t = nm[r][c]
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
                    heapq.heappush(heap, (nc, nn))
            if door == 0 and r > 0:
                nn = ((r - 1) * S + c) * 4 + 1
                nc = cst + 1
                if nc < dist.get(nn, INF):
                    dist[nn] = nc
                    heapq.heappush(heap, (nc, nn))
            if door == 1 and r < S - 1:
                nn = ((r + 1) * S + c) * 4 + 0
                nc = cst + 1
                if nc < dist.get(nn, INF):
                    dist[nn] = nc
                    heapq.heappush(heap, (nc, nn))
            if door == 3 and c < S - 1:
                nn = (r * S + c + 1) * 4 + 2
                nc = cst + 1
                if nc < dist.get(nn, INF):
                    dist[nn] = nc
                    heapq.heappush(heap, (nc, nn))
            if door == 2 and c > 0:
                nn = (r * S + c - 1) * 4 + 3
                nc = cst + 1
                if nc < dist.get(nn, INF):
                    dist[nn] = nc
                    heapq.heappush(heap, (nc, nn))
        out[src] = dist
    return out


def base_level(rooms, dist_tab, R=19):
    """D[r][0][a][b] for every root r."""
    D0 = {}
    for name, (rec, wall) in rooms.items():
        sources = [_edge_state(R, e) for e in EDGES]
        res = _grid_dijkstra_multi(rec, dist_tab, sources)
        mat = {}
        for si, e in enumerate(EDGES):
            src = sources[si]
            mat[e] = {}
            for ej in EDGES:
                mat[e][ej] = res[src].get(_edge_state(R, ej))
        D0[name] = mat
    return D0


def recurse_level(rooms, Dprev, R=19):
    """D[r][m][a][b] from D[r][m-1][a][b] (Dprev)."""
    D = {}
    mid = (R - 1) // 2
    for name, (rec, wall) in rooms.items():
        # sub-block (i,j) root = rec[i][j]; its Dprev matrix
        # state = (i*R + j)*4 + edge-index
        def sid(i, j, e):
            return (i * R + j) * 4 + EDGES.index(e)

        # crossing neighbours: from (i,j,e) cost 1 to adjacent sub-block facing edge
        # e=L -> (i,j-1,R); e=R -> (i,j+1,L); e=T -> (i-1,j,B); e=B -> (i+1,j,T)
        def cross(i, j, e):
            if e == "L":
                return (i, j - 1, "R") if j > 0 else None
            if e == "R":
                return (i, j + 1, "L") if j < R - 1 else None
            if e == "T":
                return (i - 1, j, "B") if i > 0 else None
            return (i + 1, j, "T") if i < R - 1 else None

        # edge-centre of the whole block lives in a specific sub-block:
        # L->sub(mid,0) edge L ; R->sub(mid,R-1) edge R ; T->sub(0,mid) edge T ; B->sub(R-1,mid) edge B
        anchor = {"L": (mid, 0, "L"), "R": (mid, R - 1, "R"), "T": (0, mid, "T"), "B": (R - 1, mid, "B")}

        results = {}
        for e in EDGES:
            ai, aj, ae = anchor[e]
            start = sid(ai, aj, ae)
            heap = [(0, start)]
            dist = {start: 0}
            settled = set()
            while heap:
                cst, node = heapq.heappop(heap)
                if node in settled:
                    continue
                settled.add(node)
                state, ea = divmod(node, 4)
                i, j = divmod(state, R)
                # within sub-block: edge ea -> edge eb
                root = rec[i][j]
                mat = Dprev[root]
                for eb in EDGES:
                    w = mat[EDGES[ea]][eb]
                    if w is None:
                        continue
                    nn = sid(i, j, eb)
                    nc = cst + w
                    if nc < dist.get(nn, INF):
                        dist[nn] = nc
                        heapq.heappush(heap, (nc, nn))
                # crossing to adjacent sub-block at same edge, cost 1
                cr = cross(i, j, EDGES[ea])
                if cr is not None:
                    ci, cj, ce = cr
                    nn = sid(ci, cj, ce)
                    nc = cst + 1
                    if nc < dist.get(nn, INF):
                        dist[nn] = nc
                        heapq.heappush(heap, (nc, nn))
            # distances to the four anchor states of the target edges
            mat = {}
            for ej in EDGES:
                ti, tj, te = anchor[ej]
                mat[ej] = dist.get(sid(ti, tj, te))
            results[e] = mat
        D[name] = results
    return D


def solve(rooms, expansions: int, R=19) -> int:
    dist_tab = build_room_data(rooms)
    D = base_level(rooms, dist_tab, R)
    for m in range(1, expansions + 1):
        D = recurse_level(rooms, D, R)
    return D["T"]["L"]["R"]


if __name__ == "__main__":
    real = parse_input_file(Path("inputs/day12.txt"))
    for k in (0, 1, 2):
        ans = solve(real, k)
        print(f"real k={k}: recursive answer = {ans}")