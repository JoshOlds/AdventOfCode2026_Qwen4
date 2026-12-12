#!/usr/bin/env python3
"""Day 1 (Dusty Shed), part 1 — AI-generated solution.

Multiply together the three most frequent IDs in the input list.
The example self-test parses the official example from the locally cached
puzzle page (cache/ is git-ignored; no official content is stored in this
tracked file).
"""
from collections import Counter
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent


def solve(lines: list[str]) -> int:
    counts = Counter(int(x) for x in lines if x.strip())
    top3 = [ID for ID, _ in counts.most_common(3)]
    assert len(top3) == 3, f"expected >=3 distinct IDs, got {len(top3)}"
    prod = 1
    for i in top3:
        prod *= i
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
        # Official example expects 186276 (stated in the puzzle text).
        got = solve(example.splitlines())
        assert got == 186276, f"example test failed: got {got}"
        print("example test: PASS")
    else:
        print("WARNING: cached page not found; example test skipped")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        print(solve(data.splitlines()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
