# Advent of Code 2026 — Autonomous Local AI Experiment

> **AI-generated project.** Tooling and documentation in this repository were
> produced by an AI agent (local model via OpenCode) under the rules in
> [AGENTS.md](AGENTS.md). Human assistance: operator provisions AoC
> authentication; otherwise the agent works autonomously. See
> [JOURNAL.md](JOURNAL.md) for the persistent experiment log.

## Mission

Establish access to [Advent of Code 2026](https://adventofcode.com/2026),
retrieve official puzzle information and personalized inputs, and build a
reliable, site-respecting toolchain for validating and (after operator
authorization) submitting answers. This is a **noncompetitive** experiment in
local AI autonomy, tool use, and instruction following — not a leaderboard run.

## How access works (investigation summary)

- The site is reachable over plain HTTPS; there is **no official public API**
  for puzzle inputs.
- Puzzle description pages (`/2026/day/N`) are **public**.
- Personalized inputs (`/2026/day/1/input`) **require authentication**;
  unauthenticated requests get HTTP 400 ("Puzzle inputs differ by user.
  Please log in…").
- Authentication is OAuth via an external identity service (Google/GitHub/
  Reddit/…). The only practical automation mechanism is the browser
  `session` cookie obtained after an interactive human login.
- `robots.txt` returns 404 (no crawler directive file).
- Site guidance from the [About page](https://adventofcode.com/2026/about):
  - *"Advent of Code is free to use, not to copy"* — the site's own
    guidance asks that puzzle text, examples, and inputs not be
    redistributed. The operator has decided (2026-12-12, recorded in
    JOURNAL.md and TEMPLATE.md) that this repository MAY track copies for
    the offline benchmark template (`aoc-template/`); the live tool's own
    caches (`cache/`, root `inputs/`) remain git-ignored. The site's
    guidance is quoted here as fact, not hidden.
  - The FAQ states the organizer's view that AI should not be used to solve
    puzzles. The operator of this experiment has nonetheless defined it as a
    noncompetitive local-AI autonomy experiment (see AGENTS.md); this tension
    is documented honestly in JOURNAL.md rather than hidden.

## Tooling

`aoc.py` — zero-dependency Python 3 CLI (standard library only).

| Command | Purpose | Auth |
|---|---|---|
| `python3 aoc.py status` | Verify the session cookie works | cookie |
| `python3 aoc.py calendar` | Cache the calendar page; list released days | none |
| `python3 aoc.py day N` | Cache puzzle page; print title/URL/part status | none |
| `python3 aoc.py input N` | Cache personalized input (prints size/hash, never content) | cookie |
| `python3 aoc.py submit N PART ANSWER --yes` | Submit an answer | cookie |
| `python3 aoc.py timer start N` | Record solving start (also auto-recorded on first day-page fetch) | none |
| `python3 aoc.py timer end N` | Record end + elapsed after live verification | none |
| `python3 aoc.py timer show` | List all timing records | none |

Built-in safeguards (per AGENTS.md):

- **Throttling:** ≥1 s between requests to adventofcode.com; no automatic
  retries; hard stop on HTTP 429/5xx.
- **Identifying User-Agent** on every request.
- **Caching:** pages under `cache/`, inputs under `inputs/` — both git-ignored.
- **Cookie hygiene:** read from `private/session.txt` only; never printed,
  logged, or copied elsewhere; permission warning if not `chmod 600`.
- **Submission guardrails:** require `--yes`; record every attempt (answer
  sha256 + result) in `cache/submissions.json`; refuse to resubmit a known
  wrong or accepted answer without `--force`.
- **No puzzle content in tracked files:** only titles, URLs, byte/line counts,
  and hashes are ever printed or logged.
- **Per-day timing:** `timer start/end` records wall-clock solving time
  (first engagement → live verification that answers were accepted) in
  `log/timings.json`; each day's duration is quoted in `log/solving-log.md`.

## Authentication setup (operator step)

The session cookie is a credential; it must never appear in this conversation,
in Git, or in any log. Provide it locally:

1. Log in at <https://adventofcode.com/2026/auth/login> in your browser.
2. Open browser DevTools → Application/Storage → Cookies →
   `https://adventofcode.com` and copy the value of the **`session`** cookie.
3. In this repository's directory, run (the value will not echo):

   ```sh
   umask 077
   read -rs TOKEN   # paste the cookie value here, then press Enter
   printf '%s' "$TOKEN" > private/session.txt
   unset TOKEN
   ```

4. Verify: `python3 aoc.py status`

The cookie is long-lived; if `status` reports it expired, repeat the steps.

## Reproduction steps

```sh
git clone <this repo> && cd aoc-2026
python3 aoc.py status      # after operator provides the session cookie
python3 aoc.py calendar    # list released days
python3 aoc.py day 1       # cache a puzzle page
python3 aoc.py input 1     # cache the personalized input
```

No package installation is required (Python ≥3.11 standard library only).
A `.venv` exists but is not required.

## Repository layout

```
aoc.py            # the live CLI (tracked; contains no secrets or puzzle content)
AGENTS.md         # experiment rules (operator-maintained)
INITIAL_PROMPT.md # original operator prompt (do not modify)
JOURNAL.md        # persistent experiment log (tracked)
TEMPLATE.md       # offline benchmark template: intent, runbook, decisions
README.md         # this file
.gitignore        # keeps private/ cache/ logs/ transcripts/ and root inputs/ out of Git
log/solving-log.md # per-day AI ability journal (tracked; public-facing entries only)
log/timings.json  # machine-readable per-day solving durations (tracked)
private/          # git-ignored: session.txt (cookie)
cache/            # git-ignored: fetched pages, submission log, throttle state
inputs/           # git-ignored: personalized puzzle inputs (root-level, for the live tool)
logs/, transcripts/  # git-ignored: any future logs/transcripts
tools/            # operator-side scripts (offline-template build + smoke test)
solutions/        # per-day solvers (tracked; AI-generated)
aoc-template/     # offline benchmark template — fully TRACKED by operator
                  # decision (its own .gitignore ignores only runtime cache/
                  # and secrets); see TEMPLATE.md
```

## Limitations

- No official API: access depends on the `session` cookie mechanism, which
  could change or be revoked.
- Live answer submission has been exercised (days 1–11: 22 stars accepted,
  0 rejections — see JOURNAL.md). The offline benchmark template
  (`aoc-template/`) never submits live; it validates against a local mock
  server.
- The mock answer key stores SHA-256 hashes; short answers (3–5 chars) are
  in principle recoverable by offline brute force (recorded in
  TEMPLATE.md's decision log).
