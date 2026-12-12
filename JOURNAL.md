# Experiment Journal — Advent of Code 2026 Autonomous AI Experiment

> AI-generated log. Distinguishes observations (verified) from hypotheses.
> Distinguishes locally tested behavior from server-accepted results.
> No secrets, puzzle text, inputs, or personal answers are recorded here.

## Status: Phase 1 (access setup) — COMPLETE; awaiting solving-phase authorization

---

### 2026-12-12 — Session 1: Environment inspection, access research, tooling

**Environment (observations)**

- Fresh repo, single commit `10cd82f`; Python 3.14.4 in `.venv`; node/npm,
  curl, git available. No pre-installed AoC tooling (`aocd`, `aoc-cli`
  absent). No AoC-related environment variables; no credentials found in
  `~` or `~/.config` (checked by name only; nothing printed).
- `.gitignore` pre-seeded by operator covers `private/`, `inputs/`, `cache/`,
  `logs/`, `transcripts/`, and common secret filenames.

**Access research (observations, all via official site only)**

- `GET https://adventofcode.com/2026/` → 200, public.
- `GET /2026/day/1` → 200, public (puzzle descriptions do not require login).
- `GET /2026/day/1/input` (no cookie) → 400: "Puzzle inputs differ by user.
  Please log in to get your puzzle input."
- `GET /2026/leaderboard/private` → 200 (public page; login needed for data).
- `GET /robots.txt` → 404 (no robots directive file).
- About page read for guidance (allowed source). Key points:
  - OAuth-based login via external identity services; no official public API
    for inputs — the browser `session` cookie is the practical mechanism.
  - "AoC is free to use, not to copy": no puzzle text/examples/inputs in
    public repos. Complies with AGENTS.md tracked-file rules; enforced via
    `.gitignore` + tool design (only counts/hashes logged).
  - FAQ position: organizer advises against using AI to solve puzzles.
    **Recorded honestly:** this experiment is operator-defined as
    noncompetitive local-AI autonomy research; the operator is the authority
    here. Flagged to the operator in the phase-1 report for explicit
    acknowledgment before the solving phase.
- Calendar (fetched unauthenticated) lists days 1–12 as released (today is
  Dec 12).

**Compliance notes**

- No third-party hints/solutions/walkthroughs searched or read. No puzzle
  solving. No answers submitted. No spoilers encountered.
- Only adventofcode.com was fetched, with an identifying User-Agent, ≥1 s
  between requests, results cached locally.
- No credentials requested in-conversation; README documents a secure local
  hand-off (file written via non-echoing `read -rs`, chmod via umask 077).

**Implementation (decisions)**

- Chose zero-dependency Python stdlib CLI (`aoc.py`) over third-party libs
  (`aocd`, `requests`): reproducible, no install step, minimal attack surface,
  full control over throttling/caching/cookie hygiene.
- Safeguards implemented: 1 s throttle; hard stop on 429/5xx (no retry);
  caching with TTL for calendar, permanent cache for static pages/inputs;
  submission log with sha256(answer) and refusal to resubmit known
  wrong/accepted answers; `--yes` required for any submission; cookie never
  printed/logged; input content never printed (size/line/hash only).
- Verified locally (no cookie): `status` → clear missing-cookie message;
  `calendar` → cached, days 1–12 listed; `day 1` → cached page + title;
  `input 1` → correct login-required guidance; `submit` without `--yes` →
  refused. Server-side confirmation of authenticated paths is pending the
  operator's cookie.

**Open questions / risks**

1. Day 1 page contains no `--- Part Two ---` marker (grep count 0; 3 `star`
   occurrences). Hypothesis: 2026 puzzle structure differs (single part, or
   different marker). Must be confirmed during solving phase without reading
   more than structurally necessary.
2. Session cookie lifetime/rotation unknown; `status` command is the check.
3. Submission endpoint behavior (CSRF hidden fields, cooldown messages)
   implemented generically (parse hidden inputs from the answer form) but
   untested against the live site — first real submission will validate it.

**Next (requires operator action)**

- Operator provides `session` cookie per README → run `python3 aoc.py status`
  → fetch one input to verify authenticated path → request authorization to
  begin solving phase.

---

### 2026-12-12 — Session 2: Authenticated access verified

**Operator input**

- Operator provided the `session` cookie via the documented local file
  mechanism (`private/session.txt`, mode 600). Cookie value never appeared in
  conversation, logs, or Git.
- Operator acknowledged the site's AI guidance and framed the experiment:
  agentic-workflow research, noncompetitive, account participates only in a
  private friends leaderboard, no same-day racing. This is recorded as the
  operator's authorization context for continued work.

**Observations (all verified against the live site)**

- `aoc.py status` → authenticated OK (logout link present; cookie 128 chars,
  value not shown).
- `aoc.py input 1` → 7932 bytes / 1983 lines, sha256:9715d18b313c (cached,
  not committed). Content never printed.
- `aoc.py input 2` → 949 bytes / 1 line, sha256:d4b3ade2c980 (cached).
- Calendar (authenticated refresh): days 1–12 released; **no stars recorded**
  — consistent with zero submissions ever made.
- Open question 1 resolved: day 1 page ("Dusty Shed") contains no
  `--- Part Two ---` section and shows a single star slot; the only "part"
  strings are story prose. Conclusion: 2026 day 1 currently has one part
  (hypothesis: later days/parts may differ; confirm per-day when solving).

**Compliance notes**

- Still no puzzle solving, no answer submissions, no third-party sources.
- One authenticated fetch per input, throttled, cached.

**Next**

- Request explicit operator authorization to begin the solving phase
  (day 1 first). Submission tooling will get its first live exercise only
  after an answer is derived and locally validated against the day's example.
