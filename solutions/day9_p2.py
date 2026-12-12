#!/usr/bin/env python3
"""Day 9 (Peaceful Parlor), part 2 — AI-generated solution.

Part 2 requires filling in EVERY damaged trace so that all traces form a
single connected closed loop, then summing print times over all traces.

Method: constraint propagation + backtracking search.
  Start from the part-1 fixpoint (locally deducible tiles). Each damaged
  tile ('.') must end up with exactly two connections; fixed tiles have
  their two connections dictated by their shape. Maintain per-tile state:
  used (edges decided ON, symmetric between endpoints) and off (edges
  eliminated because the endpoint is an edge/obstruction/a non-connecting
  known trace, or the neighbor decided against the edge).
  Propagation rules:
    - a tile whose available directions drop below 2 is a contradiction;
    - a tile with exactly one viable shape option is forced (cascades
      ON/OFF decisions to its neighbors);
    - when a new ON edge closes a loop, the loop must cover every
      non-obstruction tile (all traces are on the single loop), else the
      branch is pruned; when it covers everything, we have the solution.
  Search branches on the damaged tile with the fewest viable shapes.

Verification built into this solver:
  1. Self-tests solve both official part-2 examples (parsed from the
     locally cached puzzle page) and compare the full grid and the stated
     print time.
  2. The result is re-verified independently: every tile's connections
     must be mutual, and walking the loop from any trace tile must visit
     every non-obstruction tile exactly once and return to the start.
  3. The part-1 deduced tiles must be preserved (they are forced in any
     valid completion).

An exhaustive variant of the search confirmed the completion is unique
for the real input (search exhausted, exactly one solution).

cache/ is git-ignored; no official content is stored in this file.
"""
from pathlib import Path
import html as html_mod
import re
import sys
import threading

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from day9_p1 import DIRS, OPP, SHAPE_CONN, CONN_SHAPE, propagate, \
    print_time, _code_blocks  # noqa: E402


class Contradiction(Exception):
    pass


class CycleClosed(Exception):
    pass


class SolutionFound(Exception):
    def __init__(self, grid):
        super().__init__()
        self.grid = grid


class Solver:
    """Single-loop completion solver over a part-1 fixpoint grid."""

    def __init__(self, grid):
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.grid = [list(row) for row in grid]
        self.used = {}    # every non-'#' tile: directions whose edge is ON
        self.off = {}     # damaged tiles: directions decided OFF
        self.unassigned = set()
        self.total_traces = 0
        for r in range(self.rows):
            for c in range(self.cols):
                ch = grid[r][c]
                if ch == '#':
                    continue
                self.total_traces += 1
                if ch == '.':
                    self.used[(r, c)] = set()
                    self.off[(r, c)] = set()
                    self.unassigned.add((r, c))
                else:
                    self.used[(r, c)] = set(SHAPE_CONN[ch])
        for (r, c) in sorted(self.unassigned):
            for d, (dr, dc) in DIRS.items():
                nr, nc = r + dr, c + dc
                if not (0 <= nr < self.rows and 0 <= nc < self.cols):
                    self.off[(r, c)].add(d)
                elif self.grid[nr][nc] == '#':
                    self.off[(r, c)].add(d)
                elif self.grid[nr][nc] != '.':
                    if OPP[d] in SHAPE_CONN[self.grid[nr][nc]]:
                        self.used[(r, c)].add(d)
                    else:
                        self.off[(r, c)].add(d)

    def nbr(self, x, d):
        dr, dc = DIRS[d]
        return (x[0] + dr, x[1] + dc)

    def cand(self, x):
        """Directions to '.' neighbors not yet decided."""
        r, c = x
        out = set()
        for d, (dr, dc) in DIRS.items():
            nr, nc = r + dr, c + dc
            if not (0 <= nr < self.rows and 0 <= nc < self.cols):
                continue
            if self.grid[nr][nc] != '.':
                continue
            if d in self.used[x] or d in self.off[x]:
                continue
            out.add(d)
        return out

    def options(self, x):
        """Viable shapes for a damaged tile: pairs containing used[x]."""
        u = self.used[x]
        avail = u | self.cand(x)
        if len(avail) < 2:
            raise Contradiction()
        if len(u) == 2:
            return [frozenset(u)]
        rest = sorted(d for d in avail if d not in u)
        if len(u) == 1:
            return [frozenset(u | {d}) for d in rest]
        return [frozenset((a, b))
                for i, a in enumerate(rest) for b in rest[i + 1:]]

    def set_used(self, x, d):
        """Edge x->d becomes ON; the neighbor must connect back."""
        if d in self.off[x]:
            raise Contradiction()
        if d in self.used[x]:
            return
        self.used[x].add(d)
        if len(self.used[x]) > 2:
            raise Contradiction()
        y = self.nbr(x, d)
        ych = self.grid[y[0]][y[1]]
        if ych == '.':
            self.set_used(y, OPP[d])
            if self.edge_closes_loop(x, y, d):
                if self.loop_covers_all(x):
                    raise SolutionFound(self.materialize())
                raise CycleClosed()
        elif OPP[d] not in SHAPE_CONN.get(ych, ()):
            raise Contradiction()

    def set_off(self, x, d):
        """Edge x->d decided OFF; the neighbor's opposite is eliminated."""
        if d in self.used[x]:
            raise Contradiction()
        if d in self.off[x]:
            return
        self.off[x].add(d)
        opts = self.options(x)  # raises if fewer than 2 directions remain
        y = self.nbr(x, d)
        if self.grid[y[0]][y[1]] == '.':
            self.set_off(y, OPP[d])
        if len(opts) == 1:
            self.assign_forced(x, opts[0])

    def assign_forced(self, x, P):
        """Give damaged tile x the shape P; propagate ON/OFF decisions."""
        self.grid[x[0]][x[1]] = CONN_SHAPE[P]
        self.unassigned.discard(x)
        for d in sorted(self.cand(x)):
            if d in P:
                self.set_used(x, d)
            else:
                self.set_off(x, d)

    def edge_closes_loop(self, x, y, d):
        """True if x,y are connected via used edges other than x-y."""
        self.used[x].discard(d)
        self.used[y].discard(OPP[d])
        try:
            seen = {x}
            stack = [x]
            while stack:
                cur = stack.pop()
                for dd in self.used[cur]:
                    n = self.nbr(cur, dd)
                    if n not in seen:
                        seen.add(n)
                        stack.append(n)
            return y in seen
        finally:
            self.used[x].add(d)
            self.used[y].add(OPP[d])

    def loop_covers_all(self, x):
        seen = {x}
        stack = [x]
        while stack:
            cur = stack.pop()
            for dd in self.used[cur]:
                n = self.nbr(cur, dd)
                if n not in seen:
                    seen.add(n)
                    stack.append(n)
        return len(seen) == self.total_traces

    def materialize(self):
        """Grid with every loop tile's shape filled in from used edges."""
        out = [row[:] for row in self.grid]
        for (r, c), u in self.used.items():
            if out[r][c] == '.':
                out[r][c] = CONN_SHAPE[frozenset(u)]
        return out

    def snapshot(self):
        return ([row[:] for row in self.grid],
                {k: set(v) for k, v in self.used.items()},
                {k: set(v) for k, v in self.off.items()},
                set(self.unassigned))

    def restore(self, snap):
        grid, used, off, unassigned = snap
        self.grid = [row[:] for row in grid]
        self.used = {k: set(v) for k, v in used.items()}
        self.off = {k: set(v) for k, v in off.items()}
        self.unassigned = set(unassigned)

    def search(self):
        if not self.unassigned:
            return self.materialize()
        best = None
        best_opts = None
        for x in sorted(self.unassigned):
            try:
                opts = self.options(x)
            except Contradiction:
                return None
            if best_opts is None or len(opts) < len(best_opts):
                best, best_opts = x, opts
                if len(opts) == 1:
                    break
        for P in best_opts:
            snap = self.snapshot()
            try:
                self.assign_forced(best, P)
                res = self.search()
            except SolutionFound as e:
                return e.grid
            except (Contradiction, CycleClosed):
                res = None
            if res is not None:
                return res
            self.restore(snap)
        return None

    def solve(self):
        return self.search()


def verify_solution(grid_in, p1_grid, sol):
    """Independent verification of a completed grid (raises on failure)."""
    rows = len(sol)
    cols = len(sol[0])

    def in_bounds(r, c):
        return 0 <= r < rows and 0 <= c < cols

    assert not any('.' in row for row in sol), "damaged traces remain"
    # every connection mutual; nothing connects into an obstruction
    for r in range(rows):
        for c in range(cols):
            ch = sol[r][c]
            if ch == '#':
                continue
            for d in SHAPE_CONN[ch]:
                dr, dc = DIRS[d]
                nr, nc = r + dr, c + dc
                assert in_bounds(nr, nc) and sol[nr][nc] != '#', \
                    f"({r},{c}) {ch} connects into edge/obstruction"
                assert OPP[d] in SHAPE_CONN[sol[nr][nc]], \
                    f"({r},{c}) {ch} connection not mutual"
    # part-1 deductions preserved
    for r in range(rows):
        for c in range(cols):
            if p1_grid[r][c] != '.':
                assert p1_grid[r][c] == sol[r][c], \
                    f"part-1 deduction changed at ({r},{c})"
    # single loop: walk from the first trace tile
    start = next((r, c) for r in range(rows) for c in range(cols)
                 if sol[r][c] != '#')
    total_traces = sum(1 for row in sol for ch in row if ch != '#')
    seen = set()
    cur, din = start, None
    steps = 0
    while True:
        assert cur not in seen, "loop revisits a tile before closing"
        seen.add(cur)
        r, c = cur
        outs = [d for d in SHAPE_CONN[sol[r][c]] if d != din]
        assert din is None or len(outs) == 1, f"dead end at {cur}"
        d = outs[0]
        dr, dc = DIRS[d]
        nxt = (r + dr, c + dc)
        steps += 1
        if nxt == start:
            break
        assert sol[nxt[0]][nxt[1]] != '#', "loop walks into an obstruction"
        cur, din = nxt, OPP[d]
    assert len(seen) == total_traces and steps == total_traces, \
        "loop does not cover every trace exactly once"


def part2_examples_from_cache():
    """Parse both official part-2 examples from the cached page.

    Returns (ex6, ex10) with each = (input_grid, solution_grid,
    stated_time); None if unavailable.
    """
    page = ROOT / "cache" / "pages" / "day9.html"
    if not page.exists():
        return None
    body = page.read_text()
    arts = re.findall(r'<article class="day-desc">(.*?)</article>', body,
                      re.S)
    if len(arts) < 2:
        return None
    art1, art2 = arts[0], arts[1]
    blocks1 = _code_blocks(art1)
    blocks2 = _code_blocks(art2)
    if len(blocks1) < 8 or len(blocks2) < 3:
        return None

    def plain(text):
        return html_mod.unescape(re.sub(r"<[^>]+>", "", text))

    plain2 = plain(art2)
    t6 = re.search(r"above mainboard would take\s+(\d+)", plain2)
    t10 = re.search(r"larger mainboard would take\s+(\d+)", plain2)
    if not (t6 and t10):
        return None

    # 6x6: part-2 input = first block of article 2 (the part-1 final
    # grid); solution = second block. Cross-check it equals the last
    # 6x6 block of article 1 (the part-1 final grid).
    in6 = blocks2[0][1]
    sol6 = blocks2[1][1]
    p1_final6 = blocks1[4][1]
    if in6 != p1_final6:
        return None
    ex6 = (in6, sol6, int(t6.group(1)))

    # 10x10: part-1 final grid = last block of article 1; part-2
    # solution = third block of article 2.
    in10 = blocks1[-1][1]
    sol10 = blocks2[2][1]
    ex10 = (in10, sol10, int(t10.group(1)))
    return ex6, ex10


def solve_grid(grid_in):
    """Propagate part-1 rules, then complete to the single loop."""
    p1 = propagate(grid_in)
    return Solver(p1).solve()


def main() -> int:
    ex = part2_examples_from_cache()
    if ex is None:
        print("error: cached part-2 page data unavailable; run "
              "`python3 aoc.py day 9 --refresh` first", file=sys.stderr)
        return 1
    for name, (inp, sol, stated) in zip(("6x6", "10x10"), ex):
        got = solve_grid(inp)
        got_s = [''.join(row) for row in got] if got else None
        assert got_s == sol, (
            f"{name} example: solved grid != stated solution\n"
            f"got:\n{chr(10).join(got_s or [])}\nstated:\n"
            f"{chr(10).join(sol)}")
        got_time = print_time(sol)
        assert got_time == stated, (
            f"{name} example: print time {got_time} != stated {stated}")
        print(f"{name} example: grid and print time {stated} PASS")

    if len(sys.argv) > 1:
        grid = (ROOT / "inputs" / sys.argv[1]).read_text().splitlines()
        grid = [row for row in grid if row.strip()]
        p1 = propagate(grid)
        sol = solve_grid(grid)
        assert sol is not None, "no single-loop completion found"
        sol_s = [''.join(row) for row in sol]
        verify_solution(grid, p1, sol_s)
        print("independent verification: PASS "
              "(mutual connections, single loop covering every trace, "
              "part-1 deductions preserved)")
        print(print_time(sol_s))
    return 0


if __name__ == "__main__":
    # The search recurses about as deep as the number of damaged tiles;
    # run on a thread with a large stack.
    sys.setrecursionlimit(300000)
    threading.stack_size(1024 * 1024 * 1024)
    result = []

    def _run():
        result.append(main())

    thread = threading.Thread(target=_run)
    thread.start()
    thread.join()
    raise SystemExit(result[0] if result else 1)
