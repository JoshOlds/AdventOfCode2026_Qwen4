#!/usr/bin/env python3
"""Day 5 (Rhythmic Factory), part 1 — AI-generated solution.

Fancy microwave: the screen starts at 0. Button types:
  [A]     append digit A (a displayed 0 is replaced by A, not prefixed)
  [*A]    multiply by A (0 stays 0)
  [/A]    integer division (floor) by A
  [A->B]  replace every occurrence of digit A with digit B (on a displayed
          0, [0->B] turns it into B; leading zeros in the result are
          dropped by int() parsing)
  [oct]   replace the value with the digits of its octal representation
  [bksp]  remove the rightmost digit (single-digit values become 0; 0 stays 0)

Find every distinct value reachable in at most three button presses and
sum them. Depth-3 breadth-first search over the button set; the value
space stays small (each press adds at most one digit or multiplies by a
single digit, so values stay bounded by ~10^3-ish plus replacement effects).

Self-tests parse the official example buttons and stated total from the
locally cached puzzle page (cache/ is git-ignored; no official content is
stored in this tracked file).
"""
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent


def apply_button(value: int, btn: str) -> int:
    """Apply one button press; mirrors the puzzle's stated semantics."""
    if btn.startswith("[*"):
        return value * int(btn[2:-1])
    if btn.startswith("[/"):
        return value // int(btn[2:-1])
    if btn == "[oct]":
        return int(oct(value)[2:])
    if btn == "[bksp]":
        s = str(value)
        return int(s[:-1]) if len(s) > 1 else 0
    if "->" in btn:
        a, b = btn[1:-1].split("->")
        return int(str(value).replace(a, b))
    # plain [A]
    a = btn[1:-1]
    return int(a) if value == 0 else int(str(value) + a)


def reachable_within(buttons, depth: int) -> set[int]:
    """All values reachable from 0 in at most `depth` button presses."""
    reachable = {0}
    frontier = {0}
    for _ in range(depth):
        nxt = set()
        for v in frontier:
            for b in buttons:
                nxt.add(apply_button(v, b))
        reachable |= nxt
        frontier = nxt
    return reachable


def parse_buttons(text: str) -> list[str]:
    """Extract bracketed button tokens from a line of button labels."""
    return re.findall(r"\[[^\]]+\]", text)


def example_from_cache():
    """Return (example_buttons, stated_total) from the cached page."""
    page = ROOT / "cache" / "pages" / "day5.html"
    if not page.exists():
        return None
    body = page.read_text()
    m = re.search(r"<pre><code>(.*?)</code></pre>", body, re.S)
    if not m:
        return None
    buttons = parse_buttons(html_mod.unescape(m.group(1)))
    plain = html_mod.unescape(re.sub(r"<[^>]+>", "", body))
    tm = re.search(r"only once\)\s+is\s+\**(\d+)\**", plain)
    stated = int(tm.group(1)) if tm else None
    return buttons, stated


def main() -> int:
    ex = example_from_cache()
    if ex is None or ex[0] is None:
        print("warning: cached puzzle page unavailable; skipping example test",
              file=sys.stderr)
    else:
        buttons, stated = ex
        total = sum(reachable_within(buttons, 3))
        if stated is not None:
            assert total == stated, f"example: got {total}, stated {stated}"
            print(f"example: {len(buttons)} buttons -> sum {total} "
                  f"(stated {stated}) PASS")
        else:
            print(f"example: {len(buttons)} buttons -> sum {total} "
                  "(stated total not parsed)")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        buttons = parse_buttons(data)
        assert buttons, "no buttons parsed from input"
        print(sum(reachable_within(buttons, 3)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
