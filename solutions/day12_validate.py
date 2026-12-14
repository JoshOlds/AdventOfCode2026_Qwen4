"""Cross-validation for the day12 k=2 method (AI-generated, local experiment).

1. Run solve_grid on the OFFICIAL EXAMPLE (different input, R=5) for k=0..3
   against the known official answers 40 / 222 / 1168 / 6006.
2. Verify the real k=2 name map has the expected block structure:
   block (i,j) == name_map(rooms, fig(T)[i][j], 1).
3. Spot-check the flattened k=2 grid against the name map.
"""
from __future__ import annotations

import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from day12_lib import (parse_example_from_page, parse_input_file, name_map)
import day12_k2 as K2


def build(rooms):
    trans = K2.build_transitions(rooms)
    names = sorted(rooms)
    tbl = bytes.maketrans(''.join(names).encode('ascii'),
                          bytes(range(len(names))))
    int_trans = [trans[ch] for ch in names]
    types = {ch: i for i, ch in enumerate(names)}
    return tbl, int_trans, types


def main():
    # --- 1. official example ---
    ex = parse_example_from_page(Path('cache/pages/day12.html'))
    tbl, int_trans, types = build(ex)
    R = len(ex[next(iter(ex))][1])
    print(f"example: {len(ex)} rooms, R={R}")
    expected = {0: 40, 1: 222, 2: 1168, 3: 6006}
    all_ok = True
    for k, exp in expected.items():
        nm = name_map(ex, 'T', k)
        flat = K2.flatten(nm, tbl)
        ans, stats = K2.solve_grid(flat, int_trans, len(nm))
        ok = ans == exp
        all_ok &= ok
        print(f"  example k={k}: solve_grid={ans} official={exp} match={ok} "
              f"(settled={stats['settled']}, {stats['time']:.2f}s)")
    # also closed form check
    for k in (0, 1, 2, 3):
        cf = 2 * R ** (k + 2) - (R - 2) ** (k + 2) - 1
        print(f"  closed form k={k}: {cf} (official {expected[k]})")
    print(f"example all match: {all_ok}")

    # --- 2. real input k=0,1 re-check + k=2 structure ---
    rooms = parse_input_file(Path('inputs/day12.txt'))
    tbl, int_trans, types = build(rooms)
    for k, exp in ((0, 1220), (1, 37550)):
        nm = name_map(rooms, 'T', k)
        flat = K2.flatten(nm, tbl)
        ans, stats = K2.solve_grid(flat, int_trans, len(nm))
        print(f"  real k={k}: solve_grid={ans} expected={exp} match={ans == exp}")

    nm2 = name_map(rooms, 'T', 2)
    S = len(nm2)
    print(f"real k=2 name map: {S}x{len(nm2[0])} (expect 6859)")
    figT = rooms['T'][0]
    # block structure: block (i,j) rows 361i..361i+360, cols 361j..361j+360
    B = 361
    ok_blocks = 0
    for (i, j) in ((0, 0), (9, 9), (18, 18), (5, 13), (12, 3)):
        X = figT[i][j]
        ref = name_map(rooms, X, 1)
        good = True
        for u in range(B):
            row_got = nm2[i * B + u][j * B:(j + 1) * B]
            if row_got != ref[u]:
                good = False
                break
        ok_blocks += good
        print(f"  block ({i},{j}) type={X}: matches name_map({X},1) = {good}")
    print(f"block structure ok: {ok_blocks}/5")

    # --- 3. flatten spot-check at k=2 ---
    flat = K2.flatten(nm2, tbl)
    rng = random.Random(12345)
    mism = 0
    for _ in range(2000):
        r = rng.randrange(S)
        c = rng.randrange(S)
        if flat[r * S + c] != types[nm2[r][c]]:
            mism += 1
    print(f"flatten spot-check: {mism} mismatches out of 2000")


if __name__ == '__main__':
    main()