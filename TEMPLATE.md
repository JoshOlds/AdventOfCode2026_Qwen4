# TEMPLATE.md — the offline model-testing template (`aoc-template/`)

> AI-generated documentation (2026-12-12). Purpose: let any future session
> — including one resuming after context compaction — understand what the
> template folder is, how it works, and how to extend it with days that are
> not available today. Keep this file updated when the package changes.

## Intent

`aoc-template/` is a self-contained starter kit for testing different AI
models on Advent of Code 2026 with minimal or no operator oversight:

- The operator moves the folder out of this repository, hands it to a model
  together with an assignment (e.g. "solve days 1–11"), and steps back.
- The account already holds stars for days 1–11, so live submission is both
  impossible-by-policy and messy-by-practice. Instead, a **mock answer
  server** (`mock_submit.py`) validates answers against a hash-only key
  derived from the answers the account actually submitted and the site
  accepted.
- The deployment is **fully offline**: puzzle pages and inputs ship as
  pre-generated sanitized snapshots. No credentials, no network calls, no
  exposure to site outages.
- The experience mimics the live site where it matters: **Part Two is hidden
  until Part One is accepted** (locked/unlocked page views gated by mock
  acceptance state), and the mock replies RIGHT / WRONG / UNKNOWN / ALREADY /
  LOCKED the way the site replies correct / not / (n/a) / already-completed.

## Architecture

```
aoc-template/
├── AGENTS.md              model's constitution (offline rules, playbook)
├── README.md              orientation + quick start
├── aoc.py                 OFFLINE CLI: status/calendar/day/input/timer;
│                          submit DISABLED; never touches the network
├── mock_submit.py         mock answer server (sole submission path)
├── mockstate.py           shared gating state module
├── mock-answers.json      hash-only answer key (SHA-256; days 1–11) [tracked]
├── pages/                 shipped sanitized snapshots [tracked]
│   ├── dayN.locked.html      Part One only (live-site "before acceptance" view)
│   └── dayN.unlocked.html    both parts (served after Part One acceptance)
├── inputs/dayN.txt        personalized inputs [tracked]
├── JOURNAL.md             model's session records
├── log/solving-log.md     per-day solving log (public-safe ground rules)
├── solutions/             model-written solvers
└── cache/                 runtime only: materialized active views
                           (cache/pages/dayN.html), mock-state.json,
                           timings.json — deleting cache/ resets gating
```

How the pieces interact:

1. **View gating.** `aoc.py day N` reads `cache/mock-state.json` (via
   `mockstate.py`) and copies the appropriate snapshot from `pages/` to
   `cache/pages/dayN.html` (the "active view" the model reads). Locked view
   until Part One is RIGHT; unlocked view afterwards. First materialization
   auto-starts the day's timer.
2. **Validation.** `mock_submit.py submit N PART ANSWER` compares
   `sha256(answer.strip())` against `mock-answers.json`. On RIGHT it records
   the acceptance in `cache/mock-state.json`. It enforces the sequential
   unlock (Part Two submissions are LOCKED before Part One acceptance) and
   reports ALREADY for repeat acceptances. It never prints answers or hashes.
3. **Sanitization.** Snapshots are derived at BUILD time (in this repo, from
   the unredacted cached pages) by removing: the Part Two article (locked
   view only), every `<p>Your puzzle answer was <code>…</code>.</p>` line,
   the `<p class="day-success">` banner, and any answer form. Build-time
   assertions fail loudly if any answer line, banner, form, or plaintext
   answer value survives into a snapshot.
4. **Content rules (as amended by the operator, 2026-12-12).** AGENTS.md
   now restricts tracked files to: no credentials, no session data.
   Puzzle pages, inputs, and solutions may be tracked — `aoc-template/`
   is fully tracked accordingly. What still holds: the session cookie is
   excluded (the offline package needs no credentials, and session data
   remains prohibited); `cache/` stays ignored runtime state;
   `log/solving-log.md` entries stay free of puzzle text/inputs/answers
   (per the AGENTS.md solving-log rule and that file's own ground rules);
   the working model never reads `mock-answers.json` directly (template
   AGENTS.md, Research integrity).

## Current state (as of 2026-12-12)

- **Days 1–11 packaged**: locked + unlocked views, inputs, 22 hashes.
- **Day 12+ NOT packaged.** Operator decision (2026-12-12): wait. Reason:
  AoC gates Part Two server-side until Part One is accepted *on the
  account*, so for unsolved days the Part Two text does not exist anywhere
  we can fetch. Even the Part One page can only be packaged once fetched.
- **No session cookie in the template** (removed at the offline cutover,
  2026-12-12, per operator). This repo keeps its own `private/session.txt`
  for fetching/seeding — the template never needs it.
- The template's `aoc.py` is an offline-only fork; this repo's root `aoc.py`
  remains the live tool (fetch/submit/timer) used for the real experiment
  and for seeding the package.
- **Version-control state (operator commits `3cb4cc6` + `e005484`,
  2026-12-12):** the ENTIRE runnable package is tracked — instructions,
  tools, `inputs/`, `pages/` snapshots, and `mock-answers.json` (plus
  `solutions/.gitkeep`, since git cannot track empty dirs). Only runtime
  state (`cache/`) and anything secret (`private/`, session patterns) stay
  ignored. The benchmark workflow is: **clone this repo → copy
  `aoc-template/` out → a fresh AI runs it offline**; verified 2026-12-12
  by simulation (clone → copy → 43 files → byte-identical to the working
  template → full offline flow works using only the copied folder). The
  operator will never run the template in place. Consequence: benchmark
  runs inside the repo show model-written `solutions/`, `JOURNAL.md`, and
  `log/` files as repo changes — committing them afterwards is the
  natural way to record model performance. NOTE: when this tracking was
  added (commit `e005484`) it overrode the then-current AGENTS.md
  publication rule; the operator amended that rule the same day (tracked
  files: no credentials or session data — puzzle pages, inputs, and
  solutions may be tracked), so the tracking is now fully
  rule-compliant (see decision log).
- Template `aoc.py`/`mock_submit.py` smoke-tested end-to-end (gating,
  verdicts, state reset, cwd independence) on 2026-12-12; leak sweep clean.

## Runbook: generating future pages (day 12 and beyond)

Do this whenever the operator has solved a new day live and wants it added
to the offline package. All commands run from this repo's root.

**Preconditions**

- The operator has accepted Part One (and optionally Part Two) of day N
  **live** on the account — this is what unlocks the Part Two text on the
  page and makes the accepted answer visible for hash seeding.
- This repo's `private/session.txt` cookie is still valid
  (`python3 aoc.py status`).

**Steps**

1. Fetch the day page and input with the LIVE tool (main repo):
   ```
   python3 aoc.py day N --refresh      # requires the day to be accepted,
                                       # else only Part One will be present
   python3 aoc.py input N
   ```
2. Build/refresh the package artifacts:
   ```
   python3 tools/build_offline_template.py --days N
   ```
   - Writes `aoc-template/pages/dayN.locked.html` and
     `dayN.unlocked.html` (unlocked only if the page contains Part Two),
     copies the input (mode 600), and merges SHA-256 hashes into
     `aoc-template/mock-answers.json`.
   - If only Part One was accepted live: the locked view + part-1 hash are
     written; the unlocked view and part-2 hash are DEFERRED. Repeat steps
     1–2 after the operator accepts Part Two live and the page is re-fetched.
   - The tool asserts (fail-loudly) that no answer line, success banner,
     form, or plaintext answer value survives into any snapshot, and that
     article counts / Part Two presence are correct. It never prints answer
     values. A hash CONFLICT with the existing key is a hard stop —
     investigate before overwriting.
   - If the template folder has been moved elsewhere, pass
     `--template-dir /path/to/aoc-template`.
3. Smoke-test (from this repo; ends by resetting the template's cache):
   ```
   python3 tools/test_offline_template.py
   ```
   Covers gating, verdicts, state, cwd independence, and asserts no answer
   material appears in materialized views. (For benchmark days whose answer
   you must not type by hand, the test extracts answers in-process and
   never echoes them.)
4. Confirm the reset happened: `aoc-template/cache` and
   `aoc-template/log/timings.json` should not exist (the test removes
   both, so the folder ships clean).
5. Update the "Current state" section of this file and add a JOURNAL.md
   entry; commit this repo. (Since `e005484` ALL package data files are
   tracked, so regenerated snapshots/inputs/hashes for new days show up
   in `git status` — commit them together with the docs update.)

**Extending to fully-new event years** — same pattern: the build tool's
patterns are 2026-page-specific (`BASE`/YEAR live in the tools); adjust the
regexes only if AoC changes its markup, and re-verify against a real page
before trusting the output.

## Decision log

- 2026-12-12 (operator): amended the main AGENTS.md tracked-file rule to
  "no credentials or session data" — puzzle pages, inputs, and solutions
  may be tracked. This supersedes the publication-rule tension noted in
  the `e005484` entry below; the tracking is now rule-compliant. Docs
  synced the same day (README.md, TEMPLATE.md, both template docs,
  build-tool metadata, live-tool docstring). The solving-log-specific
  rule (no puzzle text/examples/inputs/answers in log entries) is
  unchanged and still applies.
- 2026-12-12 (operator): track ALL files the offline package needs
  (`inputs/`, `pages/`, `mock-answers.json`, `solutions/.gitkeep`) — the
  benchmark workflow is clone → copy out → a fresh AI runs it, and the
  operator will never run the template in place. This explicitly
  overrides the main AGENTS.md rule that tracked files stay free of
  personal inputs / puzzle text / answer material, for `aoc-template/`
  only, under explicit operator authorization. AGENTS.md itself was NOT
  modified (its rules forbid the agent editing it); the operator may amend
  it if they want the written rule to match reality. Recorded caveat:
  hashes of short answers (3–5 chars, days 1–6) are offline-brute-forceable,
  so the repo now effectively contains recoverable answer material plus
  personal inputs and official puzzle text — publishing the repo would
  publish all of it.
- 2026-12-12 (operator): drop `private/session.txt` from the template —
  fully offline, no credentials.
- 2026-12-12 (operator): strip answer forms from snapshots (the "safe"
  option; forms are inert offline and a leak/temptation vector).
- 2026-12-12 (operator): include only days 1–11 for now; wait on day 12.
- 2026-12-12 (operator): persist this documentation in the main repo for
  post-compaction revisitation.
- Earlier (2026-12-12): hash-only answer key — defeats passive leakage and
  casual reading, but very short answers (3–4 digits) remain theoretically
  recoverable by offline brute force by an actively cheating model; that
  layer is instruction-based (AGENTS.md forbids reading the key + journal
  recording). If stronger assurance is ever needed, move the key outside
  the template folder.
- Earlier: mock server replaces live submission because the account already
  holds stars (live resubmission is messy and the template's whole point is
  supervised-by-nobody benchmarking on known-answer days).

## Known simplifications (documented, deliberate)

- No "success banner" (`Both parts of this puzzle are complete!`) appears
  even after both parts are accepted; the mock's RIGHT + the model's
  journal/timer records serve that role.
- The derived locked view keeps some harmless tail chrome from the solved
  page (e.g. the "return to your Advent calendar" paragraph) since the
  answer form that normally follows it is stripped; no answer material is
  present in either view.
- `cache/` deletion resets gating state (documented in AGENTS.md/README);
  the answer key is unaffected.
- The day 9 part 2 solver from the original run MemoryErrors under the
  4 GiB cap (pre-dates the cap); unrelated to the template, but relevant
  if a model is benchmarked against that day's reference material.
