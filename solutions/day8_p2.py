#!/usr/bin/env python3
"""Day 8 (Word Pass), part 2 — AI-generated solution.

Part 2 adds a large constant (parsed from the page) to the "Password
start", so the password window sits at a position around 10^14 — far too
large to build the string explicitly. Instead we trace each window
position BACK to its source:

  After k steps the length is L_k = seed_len + k(k+1)/2 (step n appends
  n letters). Position P (1-indexed) with P > seed_len was appended on
  the unique step N with L_{N-1} < P <= L_N. That step copied the
  reverse of the N-letter window starting at position N, so position
  L_{N-1}+j holds the letter from source position 2N-j (1-indexed).
  Steps only append, so the source is a prefix of the final string and
  char(P) = char(2N-j).

  The source position 2N-j lies in [N, 2N-1] ~ sqrt(2P), so each hop
  shrinks the position from P to about sqrt(2P): the trace reaches the
  seed in O(log log P) hops (about 6 for P ~ 10^14).

Verification built into this solver:
  1. Self-test: the official part-2 example (seed, start, length and its
     stated password, with the offset applied) must reproduce exactly.
  2. The tracer was additionally validated offline against the explicit
     forward-build on thousands of positions for several seed lengths.

The offset, example parameters, and stated example password are parsed
at runtime from the locally cached puzzle page (cache/ is git-ignored;
no official content is stored in this tracked file).
"""
from pathlib import Path
import html as html_mod
import math
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from day8_p1 import parse_params  # noqa: E402


def _find_N(P, seed_len):
    """Smallest N with L_N = seed_len + N(N+1)/2 >= P (requires P > seed_len)."""
    d = P - seed_len
    N = math.isqrt(2 * d)
    while seed_len + N * (N + 1) // 2 < P:
        N += 1
    while N > 0 and seed_len + (N - 1) * N // 2 >= P:
        N -= 1
    return N


def char_at(P, seed):
    """Letter at 1-indexed position P, traced back to the seed."""
    seed_len = len(seed)
    hops = 0
    while P > seed_len:
        N = _find_N(P, seed_len)
        L_prev = seed_len + (N - 1) * N // 2
        j = P - L_prev
        assert 1 <= j <= N
        newP = 2 * N - j
        assert newP < P, "trace must strictly decrease"
        P = newP
        hops += 1
        assert hops < 1000, "trace runaway"
    assert 1 <= P <= seed_len
    return seed[P - 1]


def password_for(start, length, seed):
    return "".join(char_at(start + i, seed) for i in range(length))


def part2_from_cache():
    """Return (offset, (seed, start, length), stated_password) or None."""
    page = ROOT / "cache" / "pages" / "day8.html"
    if not page.exists():
        return None
    body = page.read_text()
    articles = re.findall(r'<article class="day-desc">(.*?)</article>',
                          body, re.S)
    if len(articles) < 2:
        return None  # part two not released
    art = articles[-1]
    plain = html_mod.unescape(re.sub(r"<[^>]+>", "", art))
    om = re.search(r"add\s+(\d+)\s+to the", plain)
    if not om:
        return None
    offset = int(om.group(1))
    pm = re.search(r"th letter:\s*([A-Za-z]+)", plain)
    stated = pm.group(1) if pm else None
    cm = re.search(r"<pre><code>(.*?)</code></pre>", art, re.S)
    params = parse_params(html_mod.unescape(cm.group(1))) if cm else None
    return offset, params, stated


def main() -> int:
    data = part2_from_cache()
    if data is None:
        print("error: part-2 page data unavailable; "
              "run `python3 aoc.py day 8 --refresh` first", file=sys.stderr)
        return 1
    offset, params, stated = data
    if params and stated is not None:
        seed, start, length = params
        got = password_for(start + offset, length, seed)
        assert got == stated, f"example: got {got}, stated {stated}"
        print(f"example: start {start}+{offset} -> {got} "
              f"(stated {stated}) PASS")
    else:
        print("warning: part-2 example not fully parsed; skipping test",
              file=sys.stderr)
    if len(sys.argv) > 1:
        inp = (ROOT / "inputs" / sys.argv[1]).read_text()
        p = parse_params(inp)
        assert p is not None, "could not parse input parameters"
        seed, start, length = p
        pw = password_for(start + offset, length, seed)
        assert set(pw) <= set(seed), "password uses letters outside the seed"
        print(pw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())