#!/usr/bin/env python3
"""Day 4 (Perilous Pier), part 1 — AI-generated solution.

Each barcode is a string over {r,o,y,g,b,v,?}; '?' positions may match any
color. The printer repeats a given instruction sequence S until it reaches
the barcode's length n (truncating), so position i receives S[i mod k] for
an instruction sequence of length k.

A period k is feasible iff, for every residue class r (mod k), all legible
colors at positions i ≡ r (mod k) agree (at most one distinct color). The
answer is the smallest feasible k (k = n is always feasible, and any
k > n is equivalent to a shorter one, so searching 1..n suffices).

The solver also constructs an actual instruction sequence for the chosen k
(known color per residue class, any color otherwise) and simulates the
printer to confirm the barcode matches — a self-check that the feasibility
rule is not just necessary but sufficient.

Self-tests parse the official example barcodes from the locally cached
puzzle page (cache/ is git-ignored; no official content is stored in this
tracked file). The example's stated grand total is asserted as a test
constant (established precedent: small stated totals only).
"""
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
ANY_COLOR = "r"  # stand-in for '?' positions when constructing instructions


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for k in range(1, n + 1):
        seen: dict[int, str] = {}
        ok = True
        for i, ch in enumerate(barcode):
            if ch == "?":
                continue
            r = i % k
            if r in seen and seen[r] != ch:
                ok = False
                break
            seen[r] = ch
        if ok:
            return k
    raise AssertionError("unreachable: k = n is always feasible")


def construct_and_verify(barcode: str) -> tuple[str, int]:
    """Build an instruction sequence of the minimum length and simulate.

    Returns (instructions, length). Asserts the simulated printout matches
    every legible position of the barcode.
    """
    k = min_instructions(barcode)
    instr = [ANY_COLOR] * k
    for i, ch in enumerate(barcode):
        if ch != "?":
            instr[i % k] = ch
    instructions = "".join(instr)
    n = len(barcode)
    printed = "".join(instructions[i % k] for i in range(n))
    for i, ch in enumerate(barcode):
        if ch != "?":
            assert printed[i] == ch, f"mismatch at {i}: {printed} vs {barcode}"
    return instructions, k


def examples_from_cache():
    """Parse the official example barcodes from the cached page.

    Returns the list of example barcode strings (order as in the prose).
    """
    page = ROOT / "cache" / "pages" / "day4.html"
    if not page.exists():
        return []
    body = page.read_text()
    m = re.search(r"<pre><code>(.*?)</code></pre>", body, re.S)
    if not m:
        return []
    content = re.sub(r"</?em>", "", html_mod.unescape(m.group(1))).strip("\n")
    return [line for line in content.split("\n") if line]


def main() -> int:
    examples = examples_from_cache()
    if not examples:
        print("warning: cached puzzle page unavailable; skipping example tests",
              file=sys.stderr)
    else:
        for barcode in examples:
            instr, k = construct_and_verify(barcode)
            print(f"example {barcode}: k={k} via {instr}")
        # Stated grand total for the official example list (test constant).
        stated_total = sum(min_instructions(b) for b in examples)
        if len(examples) == 6:
            assert stated_total == 16, f"examples total {stated_total} != stated 16"
            print("example tests: PASS (total matches stated 16)")
        else:
            print(f"note: parsed {len(examples)} examples; total {stated_total} "
                  "(stated-total check skipped)")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        barcodes = data.splitlines()
        total = 0
        for barcode in barcodes:
            instr, k = construct_and_verify(barcode)
            total += k
        print(total)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
