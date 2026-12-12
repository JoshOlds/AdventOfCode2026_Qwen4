#!/usr/bin/env python3
"""Day 5 (Rhythmic Factory), part 2 — AI-generated solution.

Same microwave and buttons as part 1, but now ANY number of button
presses, with a hardware limit: the screen displays at most four digits.
A button press that would make the displayed value exceed four digits
(> 9999) does nothing instead (the displayed value is unchanged).

Because button presses are deterministic functions on a finite state
space (0..9999), the set of reachable values is the closure of {0} under
the button functions — a simple BFS over states (not sequences), which
terminates after at most 10000 states.

Button semantics (identical to part 1, re-implemented here so this solver
is standalone):
  [A]     append digit A (a displayed 0 is replaced by A)
  [*A]    multiply by A
  [/A]    integer division (floor)
  [A->B]  replace every occurrence of digit A with B (leading zeros in
          the result are dropped by int() parsing)
  [oct]   value -> digits of its octal representation (note: oct(9999)
          has five digits, so this press does nothing on large values)
  [bksp]  remove the rightmost digit (single-digit values become 0)

Self-tests parse the official part-2 example (buttons and stated total)
from the locally cached puzzle page (cache/ is git-ignored; no official
content is stored in this tracked file).
"""
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
CAP = 9999  # at most four displayed digits


def apply_button(value: int, btn: str) -> int:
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
    a = btn[1:-1]
    return int(a) if value == 0 else int(str(value) + a)


def reachable_any(buttons) -> set[int]:
    """Closure of {0} under the buttons, skipping presses over the cap."""
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for b in buttons:
            nv = apply_button(v, b)
            if nv <= CAP and nv not in seen:
                seen.add(nv)
                stack.append(nv)
    return seen


def parse_buttons(text: str) -> list[str]:
    return re.findall(r"\[[^\]]+\]", text)


def example_from_cache():
    """Return (example_buttons, stated_part2_total) from the cached page."""
    page = ROOT / "cache" / "pages" / "day5.html"
    if not page.exists():
        return None
    body = page.read_text()
    articles = re.findall(r'<article class="day-desc">(.*?)</article>', body, re.S)
    if len(articles) < 2:
        return None  # part two not available
    # Buttons appear in a code block in the part-1 article.
    m = re.search(r"<pre><code>(.*?)</code></pre>", articles[0], re.S)
    if not m:
        return None
    buttons = parse_buttons(html_mod.unescape(m.group(1)))
    plain = html_mod.unescape(re.sub(r"<[^>]+>", "", articles[-1]))
    tm = re.search(r"obtain is\s+\**(\d+)\**", plain)
    stated = int(tm.group(1)) if tm else None
    return buttons, stated


def main() -> int:
    ex = example_from_cache()
    if ex is None or ex[0] is None:
        print("warning: part-2 example unavailable from cache; skipping tests",
              file=sys.stderr)
    else:
        buttons, stated = ex
        s = reachable_any(buttons)
        total = sum(s)
        if stated is not None:
            assert total == stated, f"example: got {total}, stated {stated}"
            print(f"example: {len(buttons)} buttons -> {len(s)} values, "
                  f"sum {total} (stated {stated}) PASS")
        else:
            print(f"example: {len(buttons)} buttons -> {len(s)} values, "
                  f"sum {total} (stated total not parsed)")
    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        buttons = parse_buttons(data)
        assert buttons, "no buttons parsed from input"
        s = reachable_any(buttons)
        print(sum(s))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
