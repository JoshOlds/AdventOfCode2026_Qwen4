#!/usr/bin/env python3
"""Smoke test for the offline AoC template — AI-generated.

Run from this repo after (re)building the package:
    python3 tools/test_offline_template.py

Covers: package basics, locked->unlocked gating via mock acceptance,
already-accepted, part-2-before-part-1 lock, wrong/unknown verdicts,
cwd independence, and state reset. Answer values are extracted in-process
from this repo's cached pages and passed to the mock — they are NEVER
printed. The test ends by resetting the template's runtime state
(aoc-template/cache and log/timings.json) so the folder ships clean.
Expects days 3, 4, 5, 7 to be packaged; the "not packaged" day is derived
dynamically (max packaged day + 1), so the test survives package
extensions.
"""
import html as html_mod
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TPL = ROOT / 'aoc-template'

FAILURES = []


def answers(day):
    body = (ROOT / 'cache/pages' / f'day{day}.html').read_text()
    return [html_mod.unescape(m).strip() for m in
            re.findall(r'Your puzzle answer was\s*<code>(.*?)</code>', body, re.S)]


def reset_template():
    """Shipping reset: remove runtime state (views, mock state, timings,
    bytecode caches) so the folder ships clean."""
    subprocess.run(['rm', '-rf', str(TPL / 'cache'), str(TPL / '__pycache__')],
                   check=True)
    timings = TPL / 'log' / 'timings.json'
    if timings.exists():
        timings.unlink()


def check(cond, label):
    tag = 'PASS' if cond else 'FAIL'
    if not cond:
        FAILURES.append(label)
    print(f'[{tag}] {label}')


def run(label, args, expect_rc, cwd=TPL):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, cwd=str(cwd))
    first = (r.stdout.strip().splitlines() or ['(no output)'])[0]
    check(r.returncode == expect_rc,
          f'{label} (rc={r.returncode}, expected {expect_rc}): {first[:90]}')
    return r


A31, A32 = answers(3)
A41, A42 = answers(4)

# Days this test exercises must be packaged; the "not packaged" day is
# derived dynamically so the test survives future package extensions.
packaged = sorted(int(p.name.split('.')[0][3:])
                  for p in (TPL / 'pages').glob('day*.locked.html'))
for d in (3, 4, 5, 7):
    check(d in packaged, f'day {d} is packaged (test prerequisite)')
UNPACKAGED = max(packaged) + 1
while (TPL / 'pages' / f'day{UNPACKAGED}.locked.html').exists():
    UNPACKAGED += 1

print('=== package basics ===')
run('aoc.py status', ['aoc.py', 'status'], 0)
run('aoc.py calendar', ['aoc.py', 'calendar'], 0)
run(f'aoc.py day {UNPACKAGED} (not packaged)', ['aoc.py', 'day', str(UNPACKAGED)], 1)
run('aoc.py input 7', ['aoc.py', 'input', '7'], 0)
run('aoc.py submit (disabled)', ['aoc.py', 'submit', '3', '1', 'x'], 1)

print('=== gating: day 3 locked -> unlock -> already ===')
run('aoc.py day 3 (fresh)', ['aoc.py', 'day', '3'], 0)
v = (TPL / 'cache/pages/day3.html').read_text()
check('id="part2"' not in v, 'locked view: Part Two absent')
check('Your puzzle answer' not in v and A31 not in v and A32 not in v,
      'locked view: no answer material')
check('<article class="day-desc">' in v, 'locked view: puzzle content intact')
run('mock day3 p1 CORRECT', ['mock_submit.py', 'submit', '3', '1', A31], 0)
st = json.loads((TPL / 'cache/mock-state.json').read_text())
check(st['accepted']['3'] == [1], f'state recorded day 3 part 1 (got {st["accepted"].get("3")})')
run('aoc.py day 3 (after accept)', ['aoc.py', 'day', '3'], 0)
v = (TPL / 'cache/pages/day3.html').read_text()
check('id="part2"' in v, 'unlocked view: Part Two present')
check(A31 not in v and A32 not in v, 'unlocked view: no answer material')
run('mock day3 p1 again', ['mock_submit.py', 'submit', '3', '1', A31], 0)

print('=== gating: part 2 locked before part 1 (day 4) ===')
run('mock day4 p2 BEFORE p1', ['mock_submit.py', 'submit', '4', '2', A42], 3)
run('mock day4 p1 CORRECT', ['mock_submit.py', 'submit', '4', '1', A41], 0)
run('mock day4 p2 CORRECT', ['mock_submit.py', 'submit', '4', '2', A42], 0)

print('=== wrong / unknown / status / cwd independence ===')
run('mock day5 p1 wrong', ['mock_submit.py', 'submit', '5', '1', '0'], 1)
run(f'mock day{UNPACKAGED} p1 unknown',
    ['mock_submit.py', 'submit', str(UNPACKAGED), '1', '12345'], 2)
r = run('mock status', ['mock_submit.py', 'status'], 0)
check('day 3' in r.stdout and 'day 4' in r.stdout, 'mock status lists acceptances')
run('mock from foreign cwd', [str(TPL / 'mock_submit.py'), 'status'], 0, cwd=ROOT)
run('aoc.py from foreign cwd', [str(TPL / 'aoc.py'), 'status'], 0, cwd=ROOT)

print('=== reset: delete cache + timings -> gating clears ===')
reset_template()
run('aoc.py day 3 (post-reset)', ['aoc.py', 'day', '3'], 0)
v = (TPL / 'cache/pages/day3.html').read_text()
check('id="part2"' not in v, 'reset restores locked view')
reset_template()

print()
if FAILURES:
    print(f'{len(FAILURES)} FAILURES: {FAILURES}')
    sys.exit(1)
print('ALL SMOKE TESTS PASSED')
