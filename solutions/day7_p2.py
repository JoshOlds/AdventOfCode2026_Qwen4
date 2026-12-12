#!/usr/bin/env python3
"""Day 7 (Lava Flows), part 2 — AI-generated solution.

Part 1 resolved SHOVEL by walking its dependency chain. Part 2 asks for
the coordinates of the location named X. X's only instruction is
"X is between CHDVH and MRDNCR", and neither operand is ever defined as
the *subject* of an instruction — but both appear as bases/operands
elsewhere, so the instructions form a web of SIMULTANEOUS linear
equations that single-equation propagation cannot fully unravel.

Every instruction is a linear equation over coordinates:
  at:      x_N = v
  from:    x_Y - x_X = d          (Y is d from X)
  between: 2*x_Z - x_X - x_Y = 0  (Z is the midpoint of X and Y)
The x and y coordinates decouple (identical coefficient matrix,
different right-hand sides), so the system is solved once per coordinate.

Method: build the full system over every referenced location name and
solve it exactly with Fraction Gauss-Jordan (reduced row echelon form).
A target is read off when its column is a pivot column AND its pivot row
has no free-column coefficients — i.e. the target is uniquely determined,
independent of the system's free variables.

Verification built into this solver:
  1. Self-test against the official part-1 example: the same linear
     solver must reproduce the example's stated SHOVEL coordinates.
  2. Substitution: the computed solution must satisfy EVERY equation of
     the system (both coordinates).
  3. Determinacy: the target's pivot row must contain no free-variable
     coefficients (proving uniqueness, not just one valid assignment).

The official example and its stated answer are parsed at runtime from
the locally cached puzzle page (cache/ is git-ignored; no official
content is stored in this tracked file).
"""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from day7_p1 import parse_instructions, example_from_cache  # noqa: E402


def _collect_names(defs):
    all_names = set(defs)
    for ds in defs.values():
        for d in ds:
            if d[0] == "from":
                all_names.add(d[3])
            elif d[0] == "between":
                all_names.add(d[1])
                all_names.add(d[2])
    return sorted(all_names)


def _build_rows(defs, idx, coord):
    rows = []
    for name, ds in defs.items():
        for d in ds:
            if d[0] == "at":
                rows.append(({idx[name]: Fraction(1)}, Fraction(d[1 + coord])))
            elif d[0] == "from":
                Y, X, dv = name, d[3], d[1 + coord]
                rows.append(({idx[Y]: Fraction(1), idx[X]: Fraction(-1)},
                             Fraction(dv)))
            else:  # between
                Z, X, Y = name, d[1], d[2]
                rows.append(({idx[Z]: Fraction(2), idx[X]: Fraction(-1),
                              idx[Y]: Fraction(-1)}, Fraction(0)))
    return rows


def _gauss_jordan(rows, nvars):
    """Exact RREF. Returns (pivot_row col->row, sol pivot col->value, R).

    NOTE: right-hand sides are stored in R[i][1] and must be updated
    in place (R[i][1] -= ...); rebinding a local scalar would silently
    drop the update.
    """
    R = [[dict(r), rhs] for r, rhs in rows]
    col_rows = defaultdict(set)
    for i, (r, _) in enumerate(R):
        for c in r:
            col_rows[c].add(i)
    pivot_row: dict[int, int] = {}
    used: set[int] = set()
    for c in range(nvars):
        piv = None
        for i in sorted(col_rows.get(c, ())):
            if i not in used and R[i][0].get(c, 0) != 0:
                piv = i
                break
        if piv is None:
            continue
        used.add(piv)
        pivot_row[c] = piv
        pr = R[piv][0]
        lead = pr[c]
        if lead != 1:
            for k in list(pr):
                pr[k] /= lead
            R[piv][1] /= lead
        pv = R[piv][1]
        for i in list(col_rows[c]):
            if i == piv:
                continue
            r = R[i][0]
            f = r.get(c, 0)
            if f == 0:
                continue
            for k in set(r) | set(pr):
                new = r.get(k, 0) - f * pr.get(k, 0)
                if new == 0:
                    if k in r:
                        del r[k]
                        col_rows[k].discard(i)
                else:
                    r[k] = new
                    col_rows[k].add(i)
            R[i][1] -= f * pv
    for i, (r, v) in enumerate(R):
        if not r and v != 0:
            raise ValueError("inconsistent system of equations")
    sol = {c: R[p][1] for c, p in pivot_row.items()}
    return pivot_row, sol, R


def solve_target(lines, target):
    """Solve the instruction system for `target`'s coordinates.

    Returns (x, y) as ints. Raises ValueError if the system is
    inconsistent or the target is not uniquely determined.
    """
    defs = parse_instructions(lines)
    names = _collect_names(defs)
    idx = {n: i for i, n in enumerate(names)}
    nvars = len(names)
    assert target in idx, f"{target} does not appear in the instructions"

    coords: dict[str, Fraction] = {}
    for coord, label in ((0, "x"), (1, "y")):
        rows = _build_rows(defs, idx, coord)
        pivot_row, sol, R = _gauss_jordan(rows, nvars)
        pivot_cols = set(pivot_row)
        ti = idx[target]
        if ti not in pivot_cols:
            raise ValueError(f"{target} is a free variable (not determined)")
        p = pivot_row[ti]
        free_in_row = [c for c in R[p][0] if c not in pivot_cols]
        if free_in_row:
            raise ValueError(
                f"{target} depends on {len(free_in_row)} free variable(s); "
                "not uniquely determined")
        coords[label] = sol[ti]
        # Substitution check: this coordinate's particular solution must
        # satisfy every equation.
        full = {names[c]: sol.get(c, Fraction(0)) for c in range(nvars)}
        for rowdict, rhs in rows:
            lhs = sum(coef * full[names[c]] for c, coef in rowdict.items())
            if lhs != rhs:
                raise ValueError(f"substitution failed for coordinate {label}")
    x, y = coords["x"], coords["y"]
    assert x.denominator == 1 and y.denominator == 1, "non-integral result"
    return int(x), int(y)


def main() -> int:
    ex = example_from_cache()
    if ex is None:
        print("warning: cached puzzle page unavailable; skipping example test",
              file=sys.stderr)
    else:
        lines, stated = ex
        if stated is None:
            print("warning: example stated answer not parsed; skipping test",
                  file=sys.stderr)
        else:
            got = solve_target(lines, "SHOVEL")
            assert got == stated, f"example: got {got}, stated {stated}"
            print(f"example: linear solver reproduces SHOVEL {got[0]},{got[1]} "
                  f"(stated {stated[0]},{stated[1]}) PASS")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        x, y = solve_target(data.splitlines(), "X")
        print(f"{x},{y}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())