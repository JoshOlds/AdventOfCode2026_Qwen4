#!/usr/bin/env python3
"""Day 8 (Word Pass), part 1 — AI-generated solution.

A string-extension algorithm grows a seed into a long string:
  On step N (N = 1, 2, 3, ...), take the N letters that start at the
  Nth letter (1-indexed) of the current string, reverse them, and append
  the result to the end of the string.

Because each step only APPENDS, the existing prefix never changes; once
the string is long enough to contain the password window
[start .. start+length-1] (1-indexed), that window is final. So we keep
stepping until len >= start+length-1, then read s[start-1 : start-1+length].

Growth is quadratic: after k steps the length is seed_len + k(k+1)/2, so
the required number of steps is small (tens) even for large start values.

Self-tests parse the official example (seed, start, length, and its
stated password) from the locally cached puzzle page (cache/ is
git-ignored; no official content is stored in this tracked file).
"""
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent


def parse_params(text):
    """Extract (seed, start, length) from a 'Seed:/Password start:/
    Password length:' block. Returns (seed, start, length) or None."""
    ms = re.search(r"Seed:\s*([A-Za-z]+)", text)
    st = re.search(r"Password start:\s*(\d+)", text)
    ln = re.search(r"Password length:\s*(\d+)", text)
    if not (ms and st and ln):
        return None
    return ms.group(1), int(st.group(1)), int(ln.group(1))


def password_for(seed, start, length):
    """Extend the seed until it can contain the password window, read it."""
    needed = start + length - 1  # 1-indexed start -> need len >= needed
    s = seed
    n = 1
    while len(s) < needed:
        # Safety: the N-letter window starting at position N must exist.
        if len(s) < 2 * n - 1:
            raise ValueError(f"string too short at step {n}")
        s = s + s[n - 1 : n - 1 + n][::-1]
        n += 1
    pw = s[start - 1 : start - 1 + length]
    assert len(pw) == length, "password window truncated"
    return pw


def example_from_cache():
    """Return (example_seed, example_start, example_length, stated_password)
    from the cached page, or None if unavailable."""
    page = ROOT / "cache" / "pages" / "day8.html"
    if not page.exists():
        return None
    body = page.read_text()
    m = re.search(r"<pre><code>(.*?)</code></pre>", body, re.S)
    if not m:
        return None
    params = parse_params(html_mod.unescape(m.group(1)))
    if params is None:
        return None
    seed, start, length = params
    plain = html_mod.unescape(re.sub(r"<[^>]+>", "", body))
    pm = re.search(r"in this example, the password is\s*([A-Za-z]+)", plain)
    stated = pm.group(1) if pm else None
    return seed, start, length, stated


def main() -> int:
    ex = example_from_cache()
    if ex is None:
        print("warning: cached puzzle page unavailable; skipping example test",
              file=sys.stderr)
    else:
        seed, start, length, stated = ex
        got = password_for(seed, start, length)
        if stated is not None:
            assert got == stated, f"example: got {got}, stated {stated}"
            print(f"example: seed {seed} -> password {got} "
                  f"(stated {stated}) PASS")
        else:
            print(f"example: seed {seed} -> password {got} "
                  "(stated not parsed)")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        params = parse_params(data)
        assert params is not None, "could not parse input parameters"
        seed, start, length = params
        print(password_for(seed, start, length))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())