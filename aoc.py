#!/usr/bin/env python3
"""Advent of Code 2026 access tool — AI-generated (OpenCode local experiment).

Zero-dependency CLI (Python 3.11+ standard library only) for:
  * fetching the public calendar and puzzle pages (cached locally),
  * fetching the personalized puzzle input (requires an authenticated session cookie),
  * submitting answers (disabled until the operator authorizes the solving phase).

Design rules (see AGENTS.md / JOURNAL.md):
  * Session cookie is read from private/session.txt (git-ignored, chmod 600).
    It is never printed, logged, or written anywhere else.
  * All remote material is cached under cache/ and inputs/ (both git-ignored).
    This tool never commits fetched material; the operator-tracked offline
    template under aoc-template/ is a deliberate, separate exception
    (see TEMPLATE.md).
  * Requests to adventofcode.com are throttled (min interval, default 1.0s)
    and never retried on 429/5xx; the tool stops and reports instead.
  * A User-Agent identifying the automation is sent on every request.
  * Submissions are recorded in cache/submissions.json; the tool refuses to
    resubmit a known-wrong or already-accepted answer without --force.

Usage:
  python3 aoc.py status                 # verify session-cookie authentication
  python3 aoc.py calendar              # list released days (cached 10 min)
  python3 aoc.py day N                 # fetch+cache puzzle page, print title
  python3 aoc.py input N               # fetch+cache personalized input (login required)
  python3 aoc.py submit N PART ANSWER  # submit an answer (requires --yes)

This file contains no secrets and no puzzle content.
"""

from __future__ import annotations

import argparse
import hashlib
import html as html_mod
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

YEAR = 2026
BASE = f"https://adventofcode.com/{YEAR}"
USER_AGENT = (
    "aoc-2026-experiment/0.1 (autonomous local AI research; "
    "operator-run; python-urllib)"
)
ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache"
PAGES = CACHE / "pages"
INPUTS = ROOT / "inputs"
PRIVATE = ROOT / "private"
LOG = ROOT / "log"
SESSION_FILE = PRIVATE / "session.txt"
SUBMISSIONS = CACHE / "submissions.json"
TIMINGS = LOG / "timings.json"
THROTTLE_FILE = CACHE / ".last_request"
MIN_INTERVAL = 1.0  # seconds between requests to adventofcode.com
CALENDAR_TTL = 600  # seconds before re-fetching the calendar/home page


# ---------------------------------------------------------------------------
# infrastructure
# ---------------------------------------------------------------------------


def _ensure_dirs() -> None:
    for d in (CACHE, PAGES, INPUTS, PRIVATE, LOG):
        d.mkdir(parents=True, exist_ok=True)


def _session_cookie() -> str | None:
    """Read the session cookie value; never print or log it."""
    if not SESSION_FILE.exists():
        return None
    value = SESSION_FILE.read_text().strip()
    if not value:
        return None
    return value


def _check_session_file_permissions() -> None:
    if not SESSION_FILE.exists():
        return
    mode = SESSION_FILE.stat().st_mode & 0o077
    if mode:
        print(
            f"WARNING: {SESSION_FILE} is group/other-accessible (mode bits "
            f"{mode:o}). Run: chmod 600 {SESSION_FILE}",
            file=sys.stderr,
        )


class HttpError(Exception):
    def __init__(self, code: int, url: str, body: str = ""):
        super().__init__(f"HTTP {code} for {url}")
        self.code = code
        self.url = url
        self.body = body[:500]


def request(
    url: str,
    *,
    method: str = "GET",
    data: dict | None = None,
    cookie: str | None = None,
    throttle: bool = True,
) -> tuple[int, str, dict]:
    """Perform a throttled request; return (status, body, headers).

    Stops hard on rate limiting (429) or server errors — no automatic retries.
    """
    _ensure_dirs()
    if throttle:
        _throttle()
        THROTTLE_FILE.write_text(str(time.time()))
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,text/plain,*/*"}
    if cookie:
        headers["Cookie"] = f"session={cookie}"
    body_bytes = None
    if data is not None:
        body_bytes = urllib.parse.urlencode(data).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=body_bytes, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.read().decode("utf-8", "replace"), dict(resp.headers)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise HttpError(429, url, "rate limited — stopping, do not retry") from None
        if e.code >= 500:
            raise HttpError(e.code, url, "server error — stopping, do not retry") from None
        body = e.read().decode("utf-8", "replace") if e.fp else ""
        raise HttpError(e.code, url, body) from None


def _throttle() -> None:
    try:
        last = float(THROTTLE_FILE.read_text())
    except (OSError, ValueError):
        return
    wait = MIN_INTERVAL - (time.time() - last)
    if wait > 0:
        time.sleep(wait)


def _strip_tags(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()


# ---------------------------------------------------------------------------
# commands
# ---------------------------------------------------------------------------


def cmd_status(_args) -> int:
    _ensure_dirs()
    _check_session_file_permissions()
    cookie = _session_cookie()
    if not cookie:
        print(f"Session cookie not found at {SESSION_FILE} (git-ignored).")
        print("Provide it per README.md 'Authentication' section, then re-run.")
        return 1
    print(f"Session cookie present ({len(cookie)} chars, value never shown).")
    status, body, _ = request(f"{BASE}/", cookie=cookie)
    if status != 200:
        print(f"Unexpected status {status} on calendar page.")
        return 1
    logged_in = "Log In" not in body and f"/{YEAR}/auth/logout" in body or 'logout' in body.lower()
    # Primary signal: presence of the logout link / user menu.
    logged_in = f"/{YEAR}/auth/logout" in body or "Log Out" in body
    if logged_in:
        print("Authenticated: calendar page shows a logged-in session. OK.")
        return 0
    print("NOT authenticated: calendar page still shows the login link.")
    print("The cookie may be expired or incorrect. Re-copy it from the browser.")
    return 1


def cmd_calendar(args) -> int:
    _ensure_dirs()
    cached = PAGES / "calendar.html"
    fresh = (
        cached.exists()
        and not args.refresh
        and time.time() - cached.stat().st_mtime < CALENDAR_TTL
    )
    if not fresh:
        cookie = _session_cookie()
        status, body, _ = request(f"{BASE}/", cookie=cookie)
        if status != 200:
            print(f"HTTP {status} fetching calendar.")
            return 1
        cached.write_text(body)
    body = cached.read_text()
    day_links = re.findall(rf'href="/{YEAR}/day/(\d+)"', body)
    days = sorted({int(d) for d in day_links})
    print(f"Calendar cached at {cached.relative_to(ROOT)}")
    print(f"Days linked on calendar: {days if days else 'none yet'}")
    return 0


def _day_page_path(day: int) -> Path:
    return PAGES / f"day{day}.html"


def cmd_day(args) -> int:
    _ensure_dirs()
    path = _day_page_path(args.day)
    if path.exists() and not args.refresh:
        body = path.read_text()
        print(f"Puzzle page served from cache: {path.relative_to(ROOT)}")
    else:
        cookie = _session_cookie()
        status, body, _ = request(f"{BASE}/day/{args.day}", cookie=cookie)
        if status != 200:
            print(f"HTTP {status} fetching day {args.day} page.")
            return 1
        path.write_text(body)
        print(f"Puzzle page cached: {path.relative_to(ROOT)} (not committed)")
        # Auto-record the solving start on the first fetch of a day's page
        # (proxy for "when the agent first begins thinking about the puzzle").
        timings = _load_timings()
        if str(args.day) not in timings:
            rec = record_start(args.day, note="auto: first day-page fetch")
            if rec:
                print(f"Timer: solving start auto-recorded for day {args.day} at {rec['iso']}.")
    title = re.search(r"<title>([^<]*)</title>", body)
    print(f"Title: {html_mod.unescape(title.group(1)) if title else '(unknown)'}")
    print(f"URL:   {BASE}/day/{args.day}")
    if "--- Part Two ---" in body:
        print("Part Two: present on page.")
    else:
        print("Part Two: not present (locked or not released).")
    return 0


def cmd_input(args) -> int:
    _ensure_dirs()
    path = INPUTS / f"day{args.day}.txt"
    if path.exists() and not args.refresh:
        print(f"Input served from cache: {path.relative_to(ROOT)} (not committed)")
        _summarize_input(path)
        return 0
    cookie = _session_cookie()
    if not cookie:
        print(f"Login required for personalized inputs; no cookie at {SESSION_FILE}.")
        print("See README.md 'Authentication'.")
        return 1
    try:
        status, body, _ = request(f"{BASE}/day/{args.day}/input", cookie=cookie)
    except HttpError as e:
        if e.code == 400:
            print("Server says login is required (HTTP 400):", e.body.strip())
            print("The session cookie may be expired; re-copy it and retry.")
        else:
            print(f"HTTP {e.code} fetching input for day {args.day}. Stopping.")
        return 1
    if status != 200:
        print(f"HTTP {status} fetching input for day {args.day}.")
        return 1
    if "log in" in body.lower() and len(body) < 500:
        print("Response looks like a login prompt, not an input. Not cached.")
        return 1
    path.write_text(body)
    print(f"Input cached: {path.relative_to(ROOT)} (not committed)")
    _summarize_input(path)
    return 0


def _summarize_input(path: Path) -> None:
    data = path.read_bytes()
    lines = data.count(b"\n") + (0 if data.endswith(b"\n") or not data else 1)
    digest = hashlib.sha256(data).hexdigest()[:12]
    print(f"  {len(data)} bytes, {lines} lines, sha256:{digest} (content not shown)")


def cmd_submit(args) -> int:
    _ensure_dirs()
    if not args.yes:
        print("Refusing to submit without --yes.")
        print("Submissions are only allowed after operator authorization (AGENTS.md).")
        return 1
    cookie = _session_cookie()
    if not cookie:
        print("No session cookie; cannot submit.")
        return 1
    _check_session_file_permissions()

    records = _load_submissions()
    key = f"{args.day}:{args.part}"
    prior = records.get(key)
    if prior:
        same = prior.get("answer_sha256") == hashlib.sha256(args.answer.encode()).hexdigest()
        if same:
            print(
                f"Refusing: a submission for day {args.day} part {args.part} with this "
                f"exact answer is already recorded ({prior.get('result')}). "
                "AGENTS.md forbids resubmitting known-wrong/accepted answers."
            )
            return 1
        if not args.force:
            print(
                f"Refusing: day {args.day} part {args.part} already has a recorded "
                f"submission ({prior.get('result')}). Use --force only with operator approval."
            )
            return 1

    # Fetch the day page fresh to collect any hidden form fields (CSRF etc.).
    status, body, _ = request(f"{BASE}/day/{args.day}", cookie=cookie)
    if status != 200:
        print(f"HTTP {status} fetching day page for form fields. Not submitting.")
        return 1
    fields = {"level": str(args.part), "answer": args.answer}
    form_re = re.compile(r"<form[^>]*action=\"[^\"]*?/answer\"[^>]*>(.*?)</form>", re.S)
    for m in form_re.finditer(body):
        for hidden in re.finditer(
            r"<input[^>]*type=\"hidden\"[^>]*>", m.group(1)
        ):
            tag = hidden.group(0)
            name = re.search(r"name=\"([^\"]+)\"", tag)
            value = re.search(r"value=\"([^\"]*)\"", tag)
            if name and value:
                fields[name.group(1)] = html_mod.unescape(value.group(1))

    try:
        status, resp_body, _ = request(
            f"{BASE}/day/{args.day}/answer", method="POST", data=fields, cookie=cookie
        )
    except HttpError as e:
        records[key] = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "answer_sha256": hashlib.sha256(args.answer.encode()).hexdigest(),
            "result": f"http-error-{e.code}",
        }
        _save_submissions(records)
        print(f"HTTP {e.code} on submission. Stopping; diagnose locally before retrying.")
        return 1

    low = resp_body.lower()
    if "merry christmas" in low or "right answer" in low or "well done" in low:
        result = "accepted"
    elif "already completed" in low:
        result = "already-completed"
    elif "did not work" in low or "not the right" in low or "incorrect" in low:
        result = "rejected"
    else:
        result = f"unknown(status={status})"
    records[key] = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "answer_sha256": hashlib.sha256(args.answer.encode()).hexdigest(),
        "result": result,
    }
    _save_submissions(records)
    print(f"Submission result: {result} (answer not logged; sha256 recorded)")
    if result == "rejected":
        print("Stopped per AGENTS.md: diagnose locally; do not resubmit this answer.")
    return 0 if result in ("accepted", "already-completed") else 1


def _load_submissions() -> dict:
    try:
        return json.loads(SUBMISSIONS.read_text())
    except (OSError, ValueError):
        return {}


def _save_submissions(records: dict) -> None:
    SUBMISSIONS.write_text(json.dumps(records, indent=2))


# ---------------------------------------------------------------------------
# per-day solving timers (operator-instructed, 2026-12-12)
# ---------------------------------------------------------------------------


def _load_timings() -> dict:
    try:
        return json.loads(TIMINGS.read_text())
    except (OSError, ValueError):
        return {}


def _save_timings(data: dict) -> None:
    _ensure_dirs()
    TIMINGS.write_text(json.dumps(data, indent=2) + "\n")


def _now_record(note: str) -> dict:
    return {
        "epoch": round(time.time(), 3),
        "iso": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "note": note,
    }


def record_start(day: int, note: str = "manual", force: bool = False) -> dict | None:
    """Record the start of work on a day. Returns the record, or None if
    a start already exists and force is not set."""
    data = _load_timings()
    key = str(day)
    entry = data.setdefault(key, {})
    if "start" in entry and not force:
        return None
    entry["start"] = _now_record(note)
    entry.pop("end", None)
    entry.pop("elapsed_seconds", None)
    _save_timings(data)
    return entry["start"]


def record_end(day: int) -> dict | None:
    """Record the end (live verification confirmed) and the elapsed time."""
    data = _load_timings()
    entry = data.get(str(day))
    if not entry or "start" not in entry:
        return None
    entry["end"] = _now_record("live verification confirmed")
    entry["elapsed_seconds"] = round(entry["end"]["epoch"] - entry["start"]["epoch"], 1)
    _save_timings(data)
    return entry


def format_elapsed(seconds: float) -> str:
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}h {m:02d}m {s:02d}s"
    if m:
        return f"{m}m {s:02d}s"
    return f"{s}s"


def cmd_timer(args) -> int:
    _ensure_dirs()
    data = _load_timings()
    if args.timer_cmd == "start":
        rec = record_start(args.day, note="manual", force=args.reset)
        if rec is None:
            print(f"Day {args.day} already has a start record; use --reset to replace.")
            return 1
        print(f"Start recorded for day {args.day} at {rec['iso']} ({rec['note']}).")
        return 0
    if args.timer_cmd == "end":
        entry = record_end(args.day)
        if entry is None:
            print(f"No start record for day {args.day}; nothing to end.")
            return 1
        print(
            f"Day {args.day}: total solving time {format_elapsed(entry['elapsed_seconds'])} "
            f"({entry['start']['iso']} -> {entry['end']['iso']})."
        )
        print("Quoted this duration in log/solving-log.md for the day's entry.")
        return 0
    if args.timer_cmd == "show":
        if not data:
            print("No timing records yet.")
            return 0
        for day in sorted(data, key=int):
            e = data[day]
            s, en = e.get("start"), e.get("end")
            line = f"day {day}: "
            line += f"start {s['iso']} ({s.get('note','')})" if s else "start -"
            line += f", end {en['iso']}" if en else ", end -"
            if "elapsed_seconds" in e:
                line += f", elapsed {format_elapsed(e['elapsed_seconds'])}"
            print(line)
        return 0
    return 1


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("status", help="verify session authentication")
    s.set_defaults(func=cmd_status)

    s = sub.add_parser("calendar", help="fetch/cache the calendar page")
    s.add_argument("--refresh", action="store_true")
    s.set_defaults(func=cmd_calendar)

    s = sub.add_parser("day", help="fetch/cache a puzzle page")
    s.add_argument("day", type=int)
    s.add_argument("--refresh", action="store_true")
    s.set_defaults(func=cmd_day)

    s = sub.add_parser("input", help="fetch/cache the personalized input")
    s.add_argument("day", type=int)
    s.add_argument("--refresh", action="store_true")
    s.set_defaults(func=cmd_input)

    s = sub.add_parser("submit", help="submit an answer (requires --yes)")
    s.add_argument("day", type=int)
    s.add_argument("part", type=int, choices=(1, 2))
    s.add_argument("answer")
    s.add_argument("--yes", action="store_true", help="confirm operator authorization")
    s.add_argument("--force", action="store_true", help="override prior-submission guard")
    s.set_defaults(func=cmd_submit)

    s = sub.add_parser("timer", help="per-day solving time records")
    timer_sub = s.add_subparsers(dest="timer_cmd", required=True)
    t = timer_sub.add_parser("start", help="record solving start for a day")
    t.add_argument("day", type=int)
    t.add_argument("--reset", action="store_true", help="replace an existing start")
    t = timer_sub.add_parser("end", help="record end + elapsed after live verification")
    t.add_argument("day", type=int)
    t = timer_sub.add_parser("show", help="list all timing records")
    s.set_defaults(func=cmd_timer)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except HttpError as e:
        print(f"HTTP error: {e}", file=sys.stderr)
        if e.body:
            print(f"Body excerpt: {e.body.strip()[:200]}", file=sys.stderr)
        return 1
    except urllib.error.URLError as e:
        print(f"Network error: {e.reason}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
