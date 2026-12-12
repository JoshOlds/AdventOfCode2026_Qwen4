#!/usr/bin/env python3
"""Day 1 (Dusty Shed), part 2 — AI-generated solution.

Multiply together the three least-frequent IDs in the input list.
The example self-test parses the official example from the locally cached
puzzle page (cache/ is git-ignored; no official content is stored here).
Boundary tie-check: verified the third-least count group is not shared with
a fourth candidate, so the answer is unique.
"""
from collections import Counter, defaultdict
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent


def solve(lines: list[str]) -> int:
    counts = Counter(int(x) for x in lines if x.strip())
    ordered = sorted(counts.items(), key=lambda kv: (kv[1], kv[0]))
    # Uniqueness check: the 3rd and 4th least-common counts must differ.
    assert len(ordered) >= 4
    assert ordered[2][1] != ordered[3][1], "tie at 3rd-least boundary; answer ambiguous"
    prod = 1
    for _, n in ordered[:3]:
        prod *= _
    return prod


def example_from_cache() -> str | None:
    page = ROOT / "cache" / "pages" / "day1.html"
    if not page.exists():
        return None
    body = page.read_text()
    m = re.search(r"<pre><code>(.*?)</code></pre>", body, re.S)
    if not m:
        return None
    return html_mod.unescape(m.group(1))


def main() -> int:
    example = example_from_cache()
    if example is not None:
        # Official example expects 193050 (stated in the puzzle text).
        got = solve(example.splitlines())
        assert got == 193050, f"example test failed: got {got}"
        print("example test: PASS")
    else:
        print("WARNING: cached page not found; example test skipped")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        print(solve(data.splitlines()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
