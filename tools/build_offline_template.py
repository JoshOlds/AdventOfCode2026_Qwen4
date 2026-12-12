#!/usr/bin/env python3
"""Build/refresh the offline AoC model-testing template — AI-generated.

Run from the MAIN project (it holds the credentials and the unredacted page
cache). Writes clean, answer-free artifacts into the template folder
(default `aoc-template/`, override with --template-dir):

  pages/dayN.locked.html    Part One-only view — what the live site shows
                            BEFORE Part One is accepted. Derived from the
                            day page by removing: the Part Two article,
                            every "Your puzzle answer was" line, the
                            day-success banner, and any answer form.
  pages/dayN.unlocked.html  Both-parts view (same sanitization, both parts
                            kept). Written only when the page actually
                            contains Part Two; aoc.py serves it after the
                            mock server accepts Part One.
  inputs/dayN.txt           personalized input, copied verbatim (mode 600)
  mock-answers.json         merged SHA-256 hashes of the accepted answers
                            (conflicts with existing hashes are a hard stop)

Preconditions per day N:
  * cache/pages/dayN.html must exist — fetch it first with the MAIN
    project's live tool:  python3 aoc.py day N --refresh
  * a part's answer hash can only be seeded if that part is ACCEPTED on
    the account (the page then shows "Your puzzle answer was ...").
  * Part Two text exists on the page only after Part One acceptance. For
    days whose Part Two is still server-gated, the locked view is built
    and the unlocked view + part-2 hash are deferred: re-run this tool
    after the operator accepts Part One live and the page is re-fetched.

Safety: never prints answer values; asserts every written view is free of
answer lines, success banners, forms, and of the day's actual answer
values. Idempotent — re-running refreshes views and merges hashes.

Usage:
  python3 tools/build_offline_template.py --days 1-11
  python3 tools/build_offline_template.py --days 12,13 --template-dir PATH
"""

from __future__ import annotations

import argparse
import hashlib
import html as html_mod
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --- page-structure patterns (verified against cached 2026 day pages) ------
ANSWER_VALUE_RE = re.compile(r"Your puzzle answer was\s*<code>(.*?)</code>", re.S)
ANSWER_PARA_RE = re.compile(r"<p>\s*Your puzzle answer was\s*<code>.*?</code>\s*\.?\s*</p>", re.S)
SUCCESS_PARA_RE = re.compile(r'<p class="day-success">.*?</p>', re.S)
FORM_RE = re.compile(r'<form[^>]*action="[^"]*?/answer"[^>]*>.*?</form>', re.S)
PART2_ARTICLE_RE = re.compile(r'<article class="day-desc">\s*<h2 id="part2">.*?</article>', re.S)
ARTICLE_OPEN = '<article class="day-desc">'
PART2_MARKER = '<h2 id="part2">'

_KEY_META = {
    "_format": "sha256 hex digest of the answer string after stripping surrounding whitespace",
    "_generated": "2026-12-12",
    "_source": "answers this account submitted to adventofcode.com/2026 and the site accepted (read from the account's own completed-day pages)",
    "_warning": "ANSWER KEY. Do not read or use outside mock_submit.py. Short answers could in principle be recovered by offline brute force; treat this file as sensitive (tracked in the operator's repo by explicit decision 2026-12-12; never read directly, never copy its contents into generated files).",
}


def parse_days(spec: str) -> list[int]:
    days: list[int] = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            a, b = chunk.split("-", 1)
            days.extend(range(int(a), int(b) + 1))
        else:
            days.append(int(chunk))
    out: list[int] = []
    for d in days:
        if d < 1:
            raise SystemExit(f"invalid day number: {d}")
        if d not in out:
            out.append(d)
    if not out:
        raise SystemExit("no days given")
    return sorted(out)


def derive_views(body: str) -> tuple[str, str, list[str], bool, int]:
    """Return (locked_html, unlocked_html, accepted_answers, has_part2, n_articles)."""
    answers = [html_mod.unescape(m).strip() for m in ANSWER_VALUE_RE.findall(body)]
    has_part2 = PART2_MARKER in body
    n_articles = body.count(ARTICLE_OPEN)

    unlocked = ANSWER_PARA_RE.sub("", body)
    unlocked = SUCCESS_PARA_RE.sub("", unlocked)
    unlocked = FORM_RE.sub("", unlocked)
    locked = PART2_ARTICLE_RE.sub("", unlocked) if has_part2 else unlocked
    return locked, unlocked, answers, has_part2, n_articles


def check_views(locked: str, unlocked: str, has_part2: bool,
                n_articles: int, answers: list[str]) -> list[str]:
    """Fail-loudly structural + leak checks. Returns a list of problems."""
    problems: list[str] = []
    for name, view, expect_p2, expect_articles in (
        ("locked", locked, False, n_articles - (1 if has_part2 else 0)),
        ("unlocked", unlocked, has_part2, n_articles),
    ):
        if "Your puzzle answer was" in view:
            problems.append(f"{name}: an answer line survived")
        if 'class="day-success"' in view:
            problems.append(f"{name}: the success banner survived")
        if "<form" in view.lower():
            problems.append(f"{name}: a form survived")
        if (PART2_MARKER in view) != expect_p2:
            problems.append(f"{name}: part-2 presence wrong (expected {expect_p2})")
        if view.count(ARTICLE_OPEN) != expect_articles:
            problems.append(f"{name}: article count {view.count(ARTICLE_OPEN)} != {expect_articles}")
        for a in answers:
            if a and a in view:
                problems.append(f"{name}: a plaintext answer value is present")
    return problems


def merge_hashes(key_path: Path, day: int, answers: list[str]) -> list[str]:
    """Merge sha256 hashes for this day's accepted answers. Never prints answers."""
    if key_path.exists():
        db = json.loads(key_path.read_text())
    else:
        db = dict(_KEY_META)
        db["days"] = {}
    days = db.setdefault("days", {})
    entry = days.setdefault(str(day), {})
    lines: list[str] = []
    for part, ans in enumerate(answers, start=1):
        h = hashlib.sha256(ans.encode()).hexdigest()
        prev = entry.get(str(part))
        if prev == h:
            lines.append(f"part {part}: hash already present (unchanged)")
        elif prev:
            raise SystemExit(
                f"CONFLICT: day {day} part {part} hash in the key differs from the "
                "page-derived one. Investigate before overwriting; stopping."
            )
        else:
            entry[str(part)] = h
            lines.append(f"part {part}: hash added")
    key_path.parent.mkdir(parents=True, exist_ok=True)
    key_path.write_text(json.dumps(db, indent=1, sort_keys=True) + "\n")
    key_path.chmod(0o600)
    return lines


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--days", required=True, help="day numbers, e.g. '1-11' or '3,7,12'")
    ap.add_argument("--template-dir", default=str(ROOT / "aoc-template"),
                    help="template folder (default: %(default)s)")
    args = ap.parse_args()

    days = parse_days(args.days)
    tpl = Path(args.template_dir)
    if not tpl.is_dir():
        raise SystemExit(f"template dir not found: {tpl}")
    snaps = tpl / "pages"
    inputs_dir = tpl / "inputs"
    snaps.mkdir(exist_ok=True)
    inputs_dir.mkdir(exist_ok=True)
    key_path = tpl / "mock-answers.json"

    failures = 0
    for day in days:
        page = ROOT / "cache" / "pages" / f"day{day}.html"
        if not page.exists():
            print(f"day {day}: FAIL — no cached page; run `python3 aoc.py day {day} --refresh` first")
            failures += 1
            continue
        body = page.read_text()
        locked, unlocked, answers, has_part2, n_articles = derive_views(body)
        problems = check_views(locked, unlocked, has_part2, n_articles, answers)
        if problems:
            print(f"day {day}: FAIL — view checks:")
            for p in problems:
                print(f"    - {p}")
            failures += 1
            continue

        (snaps / f"day{day}.locked.html").write_text(locked)
        note_parts = [f"locked view written ({len(locked)} bytes)"]
        if has_part2:
            (snaps / f"day{day}.unlocked.html").write_text(unlocked)
            note_parts.append(f"unlocked view written ({len(unlocked)} bytes)")
        else:
            note_parts.append("unlocked view DEFERRED (part 2 not on page yet)")

        src_in = ROOT / "inputs" / f"day{day}.txt"
        if src_in.exists():
            dst_in = inputs_dir / f"day{day}.txt"
            shutil.copyfile(src_in, dst_in)
            dst_in.chmod(0o600)
            note_parts.append(f"input copied ({dst_in.stat().st_size} bytes)")
        else:
            note_parts.append("input MISSING (run `python3 aoc.py input %d` first)" % day)

        hash_lines = merge_hashes(key_path, day, answers)
        note_parts.append(f"answers on page: {len(answers)}; " + "; ".join(hash_lines))

        print(f"day {day}: OK — " + "; ".join(note_parts))

    if failures:
        print(f"\n{failures} day(s) FAILED — fix the above and re-run.")
        return 1
    print("\nDone. Next: smoke-test in the template (aoc.py status / day N / "
          "mock_submit flow), then `rm -rf cache` there to reset state before shipping.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
