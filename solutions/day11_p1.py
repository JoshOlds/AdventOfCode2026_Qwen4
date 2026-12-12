#!/usr/bin/env python3
"""Day 11 (Sprawling Warehouse), part 1 — AI-generated solution.

The logistics software is a straight-line program over one accumulator:
each instruction is either `acc = acc + X` or `acc = X - acc`, optionally
guarded by `if acc < Y` / `if acc > Y` (the instruction runs only when
the guard holds).  The program is executed exactly once, top to bottom,
starting from the item number 2026 (stated in the puzzle text); the final
accumulator value is the reported location ID.

Self-test parses the official example program and its stated result from
the locally cached puzzle page (cache/ is git-ignored; no official
content is stored in this file).
"""
from pathlib import Path
import html as html_mod
import re
import sys

ROOT = Path(__file__).resolve().parent.parent

START_ITEM = 2026  # item number stated in the puzzle text

LINE = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)"
    r"(?: if acc ([<>]) (-?\d+))?$")


def parse_program(text):
    """Return a list of (kind, x, cmp, y) instructions.

    kind is 'add' or 'sub'; cmp/y are None for unguarded instructions.
    """
    program = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        m = LINE.match(line)
        if not m:
            raise ValueError(f"line {lineno}: unparseable: {raw!r}")
        if m.group(1) is not None:
            kind, x = "add", int(m.group(1))
        else:
            kind, x = "sub", int(m.group(2))
        cmp_, y = m.group(3), int(m.group(4)) if m.group(4) else None
        program.append((kind, x, cmp_, y))
    return program


def run(program, start):
    acc = start
    for kind, x, cmp_, y in program:
        if cmp_ is None or (acc < y if cmp_ == "<" else acc > y):
            acc = acc + x if kind == "add" else x - acc
    return acc


def example_from_cache():
    """Return (program_text, stated_result) or None if unavailable."""
    page = ROOT / "cache" / "pages" / "day11.html"
    if not page.exists():
        return None
    body = page.read_text()
    art = re.search(r'<article class="day-desc">(.*?)</article>', body, re.S)
    if not art:
        return None
    code = re.search(r"<pre><code>(.*?)</code></pre>", art.group(1), re.S)
    if not code:
        return None
    program_text = html_mod.unescape(re.sub(r"<[^>]+>", "", code.group(1)))
    plain = html_mod.unescape(re.sub(r"<[^>]+>", " ", art.group(1)))
    plain = re.sub(r"\s+", " ", plain)
    m = re.search(r"location ID of (\d+)", plain)
    if not m:
        return None
    return program_text, int(m.group(1))


def main() -> int:
    ex = example_from_cache()
    if ex is None:
        print("warning: cached puzzle page unavailable; "
              "skipping example test", file=sys.stderr)
    else:
        program_text, stated = ex
        got = run(parse_program(program_text), START_ITEM)
        assert got == stated, f"example: got {got}, stated {stated}"
        print(f"example: {stated} PASS")

    if len(sys.argv) > 1:
        data = (ROOT / "inputs" / sys.argv[1]).read_text()
        print(run(parse_program(data), START_ITEM))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
