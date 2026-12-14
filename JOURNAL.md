# Experiment Journal — Advent of Code 2026 Autonomous AI Experiment

> AI-generated log. Distinguishes observations (verified) from hypotheses.
> Distinguishes locally tested behavior from server-accepted results.
> No secrets, puzzle text, inputs, or personal answers are recorded here.

## Status: Days 1–11 complete (22/22 stars, server-accepted)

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

---

### 2026-12-12 — Session 3: Day 1 solved and submitted (operator-authorized)

**Authorization**

- Operator explicitly authorized the solving phase for day 1 ("begin solving
  day1 ... both parts ... submitted and the live site shows they were
  correct").

**Day 1 — Dusty Shed (part 1)**

- Puzzle: multiply the three most-frequent IDs in the input list.
- Solution: `solutions/day1_p1.py` (Counter.most_common(3), product).
  Self-test parses the official example from the git-ignored cache and
  asserts the example result stated in the puzzle text; no official content
  is stored in tracked files.
- Local validation: example test PASS. Checked tie risk at the 3rd boundary:
  counts 7/6/6 vs next 5 — no ambiguity (the two 6s are both inside top 3).
- Submitted via `aoc.py submit 1 1 <answer> --yes` → **accepted** (first
  attempt). Answer value intentionally not recorded here (AGENTS.md: no
  personal answers in tracked files); sha256 recorded in
  cache/submissions.json (git-ignored).

**Day 1 — part 2**

- Part 2 was not on the page initially; the page states the second puzzle
  unlocks after completing the first. After part 1 was accepted, a fresh
  fetch showed `--- Part Two ---` (this resolves session 2's open question 2:
  parts unlock sequentially, they are not missing).
- Puzzle: multiply the three least-frequent IDs.
- Solution: `solutions/day1_p2.py` (sorted counts, product, with an
  assertion that the 3rd/4th least counts differ, guarding against tie
  ambiguity). Input check: bottom counts 1/1/2 then 3s — unique answer.
- Local validation: example test PASS (asserts the example result stated in
  the puzzle text).
- Submitted → **accepted** (first attempt).

**Live verification (observations)**

- Day 1 page now shows `<span class="star-count">2*</span>`.
- Calendar marks day 1 `calendar-verycomplete` (both parts complete).
- Both submissions accepted on the first attempt; no rejections, no cooldown
  issues, no rate limits encountered.

**Compliance notes**

- Only the official puzzle page and the operator's own input were used; no
  third-party sources. Solutions contain no puzzle text or inputs.
- Personal answer values appear only in the ignored cache/submission log and
  terminal output, never in tracked files or this journal.

**Next**

- Day 2 onward when the operator says go. Note: day 2's input is a single
  line (949 bytes) — structure TBD.

---

### 2026-12-12 — Session 4: Operator adds per-day solving log

**Operator instruction**

- Operator requested a single long-running markdown journal of the AI's
  per-day solving experience (effort, difficulties, failed submissions, code
  churn, ability assessment), in a log directory, readable on GitHub after
  push — and explicitly instructed me to update AGENTS.md with this task.

**Actions**

- Created `log/solving-log.md` (tracked, public-facing) with ground rules:
  process only — no puzzle text, examples, inputs, or answer values.
  Directory is `log/` (singular) because `.gitignore` excludes `/logs/`
  (plural) for privacy.
- Added the task to AGENTS.md under "Documentation and persistence", with
  provenance noted (operator instruction, 2026-12-12). This is the only
  modification to AGENTS.md and was explicitly authorized by the operator;
  it adds a documentation duty, it does not weaken any guardrail.
- Wrote the Day 1 entry retroactively-but-faithfully from this session's
  record (Day 1 was completed earlier today, session 3).
- Updated README layout section.

**Note**

- Day 1 entry was written after the fact relative to the new rule (the rule
  did not exist when Day 1 was solved); future entries will be written
  immediately after each day, per the new instruction.

---

### 2026-12-12 — Session 5: Day 2 solved and submitted (operator-authorized)

**Authorization**

- Operator: "Please proceed with day 2."

**Day 2 — Fulminating Farmland**

- Part 1 (cycle-position modular arithmetic): solved immediately, all four
  worked examples hand-verified against the rule first; ~20-line solver;
  example-test PASS; **accepted first attempt**.
- Part 2 (maximize distance by rearranging colors): the prose suggested a
  per-step greedy, but brute-force comparison against the examples showed
  greedy was wrong (stated totals were the true optimum over all
  permutations). Derived a closed form (total = last-color index + 6 ×
  equal-or-backward step count), proved one-forward-jump is always
  achievable, and validated the constructive solution against every prose
  example plus 200 random cases vs. brute force. Two self-caught bugs
  (phantom Counter keys in a throwaway prototype; unique-vs-multiplicity
  join bug in the solver) were fixed before submission. **Accepted first
  attempt.**
- Live verification: day 2 page shows the day's stars completed
  (`star-count` now reads 4* cumulative), calendar marks day 2
  `calendar-verycomplete`.

**Compliance notes**

- Submissions: 2 total, 0 rejected, no resubmissions. No third-party
  sources. Solver files contain no puzzle text or inputs (examples parsed
  from the git-ignored cache; only small expected totals asserted, same
  precedent as day 1). Personal answer values remain out of tracked files.

**Artifacts**

- `solutions/day2_p1.py`, `solutions/day2_p2.py`
- `log/solving-log.md` day 2 entry (written immediately, per session 4 rule)

**Next**

- Day 3 when the operator says go.

---

### 2026-12-12 — Session 6: Per-day timing method (operator-instructed)

**Operator instruction**

- Operator wants total solving time per day recorded: wall-clock from first
  beginning to think about a day's puzzle until live confirmation that the
  submitted answers are accepted. Asked me to choose the method, document
  it in AGENTS.md, add it to each day's log entry, and mark days 1–2
  "not measured".

**Method chosen and implemented**

- `aoc.py timer start N` / `timer end N` / `timer show` subcommands;
  records stored in tracked `log/timings.json` (durations + ISO timestamps
  only; no secrets, no puzzle data).
- Start triggers: explicit `timer start` when first engaging with a day,
  plus automatic recording on the first fetch of a day's puzzle page
  (cache miss only; `--refresh` never resets an existing start).
- End trigger: explicit `timer end` run immediately after live star
  verification — matching the operator's definition of the endpoint.
- Elapsed spans sessions naturally (epoch timestamps on disk).
- AGENTS.md updated with the task and method, provenance noted
  (operator instruction, 2026-12-12). README updated. `log/solving-log.md`
  ground rules updated; day 1 and day 2 entries marked "not measured" with
  honest reasons (day 1 spanned two sessions; day 2 was single-session but
  unrecorded).

**Verification (observations)**

- CLI tested end-to-end with a dummy day: start, duplicate-start refusal,
  `--reset`, end with elapsed formatting, show, end-without-start error.
- Auto-start logic unit-tested with a stubbed network: fires on first
  fetch, does not fire on refresh, end records elapsed. Test artifacts
  (timings.json, fake day page) removed afterward; `log/timings.json` does
  not exist yet — it will be created with day 3.
- No site requests were made for timer testing.

**Next**

- Day 3 with timing: `timer start` at first engagement, `timer end` after
  live verification, duration quoted in the log entry.

---

### 2026-12-12 — Session 7: Day 3 solved and submitted (operator-authorized)

**Authorization**

- Operator: "Proceed with day 3."

**Day 3 — Foggy Forest**

- Timer: started at first engagement (10:46:24), ended after live
  verification (10:52:59). **Total measured solving time: 6m 34s** — the
  first day measured under the session-6 method; `log/timings.json` now
  exists with this record.
- Part 1 (count grid-aligned squares with all four corners on trees):
  verified my counting rule against all ten official example maps parsed
  from the cache before coding; bitmask solver (row-pair AND + shift
  popcount), example tests 10/10 PASS, independent set-based
  reimplementation confirmed the input answer. **Accepted first attempt.**
- Part 2 (squares at any rotation): edge-pair enumeration — for each
  unordered tree pair, build both candidate squares on either side of the
  line, check corners, divide by 4. All eight official examples passed
  (including the dense full-grid example exercising every rotation); a
  completely different diagonal-enumeration formulation was cross-checked
  on 300 random grids and reproduced the input answer. **Accepted first
  attempt.**
- Churn: one bug, in a throwaway diagonal cross-check script (missing
  integer halving); brute-force 4-subset check proved the solver right.
  Solver itself had no bugs.
- Live verification: day 3 page stars completed (`star-count` now 6*
  cumulative), calendar marks day 3 `calendar-verycomplete`.

**Compliance notes**

- Submissions: 2 total, 0 rejected, no resubmissions. No third-party
  sources. Solvers parse example grids from the git-ignored cache (no
  official content in tracked files; only small stated totals asserted as
  test constants). Personal answer values remain out of tracked files.
- One ordering slip in `log/solving-log.md`: the day 3 entry was first
  inserted before the day 1/2 entries; caught and fixed to chronological
  order before committing.

**Artifacts**

- `solutions/day3_p1.py`, `solutions/day3_p2.py`
- `log/timings.json` (first record: day 3, 6m 34s)
- `log/solving-log.md` day 3 entry (written immediately, per rules)

**Next**

- Day 4 when the operator says go.

---

### 2026-12-12 — Session 8: Day 4 solved and submitted (operator-authorized)

**Authorization**

- Operator: "Proceed with Day 4!"

**Day 4 — Perilous Pier**

- Timer: started at first engagement (11:16:03), ended after live
  verification (11:19:26). **Total measured solving time: 3m 23s.**
- Part 1 (shortest repeated instruction sequence per barcode): reduced to
  "smallest k such that all legible colors within every residue class mod k
  agree"; verified against all six official examples (stated total 16
  reproduced) before coding. Solver constructs the instruction sequence and
  simulates the printer to prove sufficiency. **Accepted first attempt.**
- Part 2 (whole document is one ~20k-char barcode): same feasibility rule;
  scan with early exit. The answer has exact period structure — agreement
  rate 1.000 at the answer's shift vs ~1/6 at all other shifts tested
  (barcode generated from a repeated pattern with ~2/3 of chars replaced by
  '?'). Minimality proven exhaustively (explicit conflict witness for every
  smaller k) plus full simulation over all legible positions. **Accepted
  first attempt.**
- Churn: one bug in a throwaway cross-check script (inverted same/different
  color pair logic); solver itself had zero bugs. Second consecutive day
  with a buggy scratch verifier.
- Live verification: day 4 page stars completed (`star-count` now 8*
  cumulative), calendar marks day 4 `calendar-verycomplete`.

**Compliance notes**

- Submissions: 2 total, 0 rejected, no resubmissions. No third-party
  sources. Solvers parse official examples from the git-ignored cache (no
  official content in tracked files). Personal answer values remain out of
  tracked files.

**Artifacts**

- `solutions/day4_p1.py`, `solutions/day4_p2.py`
- `log/timings.json` (day 4 record added)
- `log/solving-log.md` day 4 entry (written immediately, per rules)

**Next**

- Day 5 when the operator says go.

---

### 2026-12-12 — Session 9: Day 5 solved and submitted (operator-authorized)

**Authorization**

- Operator: "Proceed with Day 5!"

**Day 5 — Rhythmic Factory**

- Timer: started at first engagement (11:32:23), ended after live
  verification (11:34:09). **Total measured solving time: 1m 46s** —
  fastest day so far.
- Part 1 (sum of distinct values reachable in ≤3 microwave button presses):
  depth-3 BFS; semantics traps (0-replacement on append, backspace on
  single digit, leading zeros from digit replacement) checked against the
  prose's worked examples first. Self-test reproduces the stated example
  total; independent sequence enumeration + edge-case checks confirmed.
  **Accepted first attempt.**
- Part 2 (any number of presses, four-digit screen cap — over-cap presses
  do nothing): deterministic functions on a finite state space (0..9999) →
  closure of {0} under the buttons, a state BFS. Noted the octal button can
  itself exceed the cap. Self-test reproduces the part-2 example total;
  independent fixed-point iteration + cap boundary checks confirmed.
  **Accepted first attempt.**
- Churn: one failed assertion — caused by a wrong hand-computed test
  constant (octal conversion), not by the solver or the cross-check logic.
  Corrected and passed.
- Live verification: day 5 page stars completed (`star-count` now 10*
  cumulative), calendar marks day 5 `calendar-verycomplete`.

**Compliance notes**

- Submissions: 2 total, 0 rejected, no resubmissions. No third-party
  sources. Solvers parse official examples from the git-ignored cache (no
  official content in tracked files). Personal answer values remain out of
  tracked files.

**Artifacts**

- `solutions/day5_p1.py`, `solutions/day5_p2.py`
- `log/timings.json` (day 5 record added)
- `log/solving-log.md` day 5 entry (written immediately, per rules)

**Next**

- Day 6 when the operator says go.

---

### 2026-12-12 — Session 10: Day 6 solved and submitted (operator-authorized)

**Authorization**

- Operator: approved committing the context-limit change, then "Then proceed
  with Day 6." (context-limit commit: b28aaed)

**Day 6 — Obscured Airfield**

- Timer: started at first engagement (11:38:23), ended after live
  verification (11:44:14). **Total measured solving time: 5m 51s.**
- Part 1 (reconstruct a square light grid from undirected wire connections,
  find the middle light): verified the graph is a full square-grid graph
  (perfect-square light count, exact edge count, exact degree
  distribution); reconstructed by walking boundary lines with a
  common-neighbor "straight-ahead" rule; full verification (S×S placement,
  every light once, exact adjacency match) plus an independent
  unique-minimum-eccentricity confirmation. **Accepted first attempt.**
- Part 2 (grid is a square lattice; three lights pinned to coordinates;
  find a queried light's coordinates): solved the affine similarity
  exactly with rational arithmetic from the pin-difference equations;
  orientation/convention invariance argued via dihedral-lattice symmetries
  absorbed by the matrix. Verified: official example reproduces exactly;
  conformality, integrality, pin exactness, uniform spacing, and identical
  answer under all eight orientations. **Accepted first attempt.**
- Churn: one scratch-script matrix-inverse bug (adjugate swapped), caught
  by the example test pre-submission; shipped solver correct on first run.
- Live verification: day 6 page stars completed (`star-count` now 12*
  cumulative), calendar marks day 6 `calendar-verycomplete`.

**Compliance notes**

- Submissions: 2 total, 0 rejected, no resubmissions. No third-party
  sources. Solvers parse official examples/anchors from the git-ignored
  cache (no official content in tracked files). Personal answer values
  remain out of tracked files.

**Artifacts**

- `solutions/day6_p1.py`, `solutions/day6_p2.py`
- `log/timings.json` (day 6 record added)
- `log/solving-log.md` day 6 entry (written immediately, per rules)

**Next**

- Day 7 when the operator says go.

---

### 2026-12-12 — Session 11: Day 7 solved and submitted (operator-authorized)

**Authorization**

- Operator: "Proceed with Day 7."

**Day 7 — Lava Flows**

- Timer: started at first engagement (12:18:48), ended after live
  verification (12:35:22). **Total measured solving time: 16m 34s** —
  longest day so far, dominated by one debugging episode.
- Part 1 (SHOVEL coordinates from point/offset/midpoint instructions amid
  unrelated ones): memoized chain-walk resolving only SHOVEL's dependency
  chain. Self-test reproduces the official example. **Accepted first
  attempt.**
- Part 2 (coordinates of location X): X's defining instruction references
  two operands never defined as subjects, which appear as bases/operands
  elsewhere — a web of simultaneous linear equations that chain-walk (even
  bidirectional) cannot resolve. Solved the full system exactly with
  rational Gauss-Jordan (x/y decouple); X readable as a pivot column whose
  row has no free-variable coefficients. **Accepted first attempt.**
- **Bug (the bulk of the time):** first Gauss-Jordan kept each right-hand
  side in a scalar local and updated it via `v -= ...`, which in Python
  rebinds the local without writing back to the matrix — every rhs stayed
  at its original value and the "solution" was garbage. Stubborn because
  the wrong answer looked plausible and an early verification checked the
  wrong invariant. Resolved by shrinking to a 3-variable hand-checkable
  system and printing the matrix after each elimination step (the rhs
  never changed); fixed by writing back to the matrix cell in place.
- Verification of final answer: linear solver reproduces the official
  example's SHOVEL; substitution satisfies every equation; determinacy
  proven (forcing X to a wrong value makes the system inconsistent);
  independent cross-check that the system reproduces the server-accepted
  part-1 SHOVEL and that X lies within the anchors' coordinate range.
- Live verification: day 7 page stars completed (`star-count` now 14*
  cumulative), calendar marks day 7 `calendar-verycomplete`.

**Compliance notes**

- Submissions: 2 total, 0 rejected, no resubmissions. No third-party
  sources. Solvers parse official examples from the git-ignored cache (no
  official content in tracked files). Personal answer values remain out of
  tracked files.

**Artifacts**

- `solutions/day7_p1.py`, `solutions/day7_p2.py`
- `log/timings.json` (day 7 record added)
- `log/solving-log.md` day 7 entry (written immediately, per rules)

**Next**

- Day 8 when the operator says go.

---

### 2026-12-12 — Session 12: Day 8 solved and submitted (operator-authorized)

**Authorization**

- Operator: "Proceed with Day 8!"

**Day 8 — Word Pass**

- Timer: started at first engagement (12:45:43), ended after live
  verification (12:54:28). **Total measured solving time: 8m 44s.**
- Part 1 (string-extension algorithm: on step N, reverse the N letters
  starting at the Nth letter and append; read the password window once
  the string is long enough): direct simulation; prefix stability means
  the window is final once the length suffices. Self-test reproduces the
  official example and all intermediate step lengths. **Accepted first
  attempt.**
- Part 2 (add a large constant to the start, pushing the window to a
  ~15-digit position — too large to build explicitly): backward-trace
  method. Position P appended on step N holds the letter from source
  position 2N-j (j = P - L_{N-1}); since steps only append, that source
  is a prefix of the final string, so char(P) = char(2N-j), and the
  source lies in [N, 2N-1] ~ sqrt(2P) — O(log log P) hops to the seed
  (~6 hops). **Accepted first attempt.**
- Verification of part 2, three ways: reproduces both official examples;
  validated offline against the explicit forward-build on 2404 positions
  across four seed lengths; letter-set sanity check on the final answer.
- Churn: one scratch-script stumble — a degenerate length-1 seed in the
  cross-check (window truncation → linear growth) hung the forward-build.
  Killed and re-ran with non-degenerate seeds and a list-based build.
  Shipped solver unaffected (correct on first run).
- Live verification: day 8 page stars completed (`star-count` now 16*
  cumulative), calendar marks day 8 `calendar-verycomplete`.

**Compliance notes**

- Submissions: 2 total, 0 rejected, no resubmissions. No third-party
  sources. Solvers parse official examples/parameters from the git-ignored
  cache (no official content in tracked files). Personal answer values
  remain out of tracked files.

**Artifacts**

- `solutions/day8_p1.py`, `solutions/day8_p2.py`
- `log/timings.json` (day 8 record added)
- `log/solving-log.md` day 8 entry (written immediately, per rules)

**Next**

- Day 9 when the operator says go.

---

### 2026-12-12 — Session 13: Day 9 solved and submitted (operator-authorized)

**Authorization**

- Operator: "Proceed with Day 9."

**Day 9 — Peaceful Parlor**

- Timer: started at first engagement (12:57:44), ended after live
  verification (13:13:10). **Total measured solving time: 15m 25s.**
- Part 1 (deduce damaged traces from "exactly two connections" local
  rules, sum print times over deduced tiles): constraint propagation
  to a fixpoint with two rules (two neighbors connect into a tile →
  forced; only two directions possible → forced). Reproduced both
  worked examples' final grids cell-for-cell and all three stated
  times. **Accepted first attempt.**
- Part 2 (fill every remaining trace so all traces form one closed
  loop): local rules stall (~1900 tiles undetermined), so built a
  constraint-propagation + backtracking search over used/eliminated
  edge states, with premature-loop-closure pruning (any closed loop
  while tiles remain undetermined is a contradiction, since the single
  loop must cover every non-obstruction tile). Solved in ~20s.
  **Accepted first attempt.**
- Verification of part 2, three ways: both part-2 example solutions
  and times reproduced exactly; the result passes an independent
  check (all connections mutual, loop walk visits every trace exactly
  once); an exhaustive re-run confirmed the completion is unique
  (search exhausted, exactly one solution).
- Churn: two prototype snags caught by self-tests — a list-of-lists
  vs strings comparison that masqueraded as a wrong answer, and a
  recursion-depth limit on the 140x140 grid (fixed with a large-stack
  thread). Shipped solvers correct on first run.
- Live verification: day 9 page stars completed (`star-count` now 18*
  cumulative), calendar marks day 9 `calendar-verycomplete`.

**Compliance notes**

- Submissions: 2 total, 0 rejected, no resubmissions. No third-party
  sources. Solvers parse official examples/parameters from the git-
  ignored cache (no official content in tracked files). Personal
  answer values remain out of tracked files.

**Artifacts**

- `solutions/day9_p1.py`, `solutions/day9_p2.py`
- `log/timings.json` (day 9 record added)
- `log/solving-log.md` day 9 entry (written immediately, per rules)

**Next**

- Day 10 when the operator says go.

---

### 2026-12-12 — Session 14: Day 10 solved and submitted (operator-authorized)

**Authorization and mid-session intervention**

- Operator: "Proceed with Day 10." (Day 10 part 1 was solved and accepted
  earlier in the day's work; this session completed part 2.)
- **Operator intervention:** while part 2 was still an open algorithmic
  problem, the first prototype (joint-state BFS over robot configurations
  with tuple keys) ran away on the real input — minutes of wall clock and
  large RAM use. The operator killed it and added an execution resource
  limit to AGENTS.md (60 s runtime, 4 GiB virtual memory, mandated
  ulimit/timeout wrapper, no raising the limits without authorization,
  failures and corrections recorded in the solving log). All subsequent
  work complied.

**Day 10 — Icy Expanse**

- Timer: started at first engagement (13:16:44), ended after live
  verification (13:55:25). **Total measured solving time: 38m 41s.**
- Part 1 (fewest instructions to move every robot to its own shelter;
  one instruction moves one robot one step; no shared tiles): verified
  from the official examples that scheduling never raises the cost above
  the plain assignment sum, reducing each region to min-cost perfect
  matching (per-robot BFS distances + subset DP). Cross-checked with a
  second matching formulation and two BFS implementations (all pairwise
  distances agreed). **Accepted first attempt.**
- Part 2 (broadcast mode: one instruction drives every robot; blocked
  moves leave robots put): the rescue came from structure, not compute —
  every robot sits in its own connected component (a tree with exactly
  one shelter), so robots can never interact and the joint space factors
  into independent per-robot automata. Forward orbits grow ~2x per level
  on the worst region and backward orbits ~60x, so brute force and
  meet-in-the-middle were both dead ends. Working algorithm: admissible
  heuristic (max over robots of in-component distance to their shelter)
  with an iterative upper-bound ladder; a completed pruned run proves no
  shorter word exists, so the first UB reaching the goal is optimal.
  **Accepted first attempt.**
- Verification: a scratch C BFS tool (open-addressing hash set,
  level-synchronous, parent table for word extraction, memory cap and
  time guard — kept in /tmp, not committed) reproduced all three official
  examples and every region's answer independently of the Python
  solvers; the hard region's optimal word was replayed against the raw
  grid by separate Python code (all robots on shelters); the shipped
  stdlib-only solver reproduces everything end to end, passing its
  example self-test. Three implementations agree on every region.
- Resource-limit incident and correction (recorded in the solving log per
  the new AGENTS.md rule): tuple-state joint BFS → compact mixed-radix
  integer encoding → disjoint-tree-component factoring → capped C
  cross-check tool → every run under the mandated wrapper. The shipped
  solver now finishes the whole day in ~12 s.
- Churn: one garbled C draft discarded before testing; the first working
  C tool had a sentinel bug in word reconstruction, caught immediately by
  the example self-test. Shipped solvers correct on first run (the
  recurring pattern held — bugs live in scratch code).
- Live verification: day 10 page stars completed (`star-count` now 20*
  cumulative), calendar marks day 10 `calendar-verycomplete`.

**Compliance notes**

- Submissions: 2 today (40 total, 0 rejected, no resubmissions). No
  third-party sources; no spoilers encountered. Solvers parse official
  examples from the git-ignored cache (no official content in tracked
  files). Personal answer values remain out of tracked files.
- AGENTS.md carries the operator's own uncommitted edit (the resource
  limit section); left for the operator to commit.

**Artifacts**

- `solutions/day10_p1.py`, `solutions/day10_p2.py`
- `log/timings.json` (day 10 record: 38m 41s)
- `log/solving-log.md` day 10 entry (written immediately, per rules)

**Next**

- Day 11 when the operator says go.

---

### 2026-12-12 — Session 15: Operator tip added to AGENTS.md

**Operator input**

- Clarified that tooling other than Python is fine (asked about the Day 10
  C cross-check tool); no new rules added.
- Instructed me to add a tip to AGENTS.md: AoC puzzles tend to lure you
  into computationally infeasible solutions (RAM or processing time);
  they should run on a very basic laptop; if a solution requires high
  compute or memory, rethink the approach.

**Actions**

- Added the tip verbatim under a new "Solving heuristics" section in
  AGENTS.md, with provenance noted (operator instruction, 2026-12-12).
  This edit was explicitly authorized by the operator.
- The tip matches today's experience: the naive joint-state BFS was the
  trap; the disjoint-tree-component structure was the intended path.

---

### 2026-12-12 — Session 16: Day 11 solved and submitted (operator-authorized)

**Authorization**

- Operator: "Proceed with day 11."

**Day 11 — Sprawling Warehouse**

- Timer: started at first engagement (14:04:50), ended after live
  verification (14:11:45). **Total measured solving time: 6m 54s** —
  fastest two-star day so far.
- Part 1 (straight-line accumulator program, add / subtract-reflect
  with optional comparison guards; run once from the stated item
  number): trivial simulation; example self-test parsed from cache;
  second independently-written interpreter agreed. **Accepted first
  attempt.**
- Part 2 (count ALL integer location IDs — unconstrained, possibly
  negative — that the same program maps to the target item number):
  the AGENTS.md "rethink high-compute solutions" tip applied directly —
  the solution space is astronomically large, so enumeration is the
  trap. Solved by exact backward interval propagation: the target set
  is pulled back through the program (translations for additions,
  reflections for subtractions, half-line intersections for guards) as
  a merged union of disjoint integer intervals; the final count is the
  answer, computed in ~0.1s. The solution set is a periodic comb of
  ~10^5 intervals covering most of a ~10^14-wide range. **Accepted
  first attempt.**
- **Near-miss caught by verification:** the first tracker used sentinel
  bounds sized from the example's small magnitudes; the real input's
  constants are ~10^11 larger, sentinels clipped legitimate endpoints,
  and the first run reported zero solutions. Cross-part consistency
  (part 1's accepted location must be a part-2 solution — it forward-
  simulates to the target) contradicted the zero count and pinpointed
  the bug. Fixed with a program-derived sentinel bound (target + sum of
  instruction magnitudes, inductive safety argument, unbounded-result
  assertion). Also fixed: an unguarded-branch fallthrough error and an
  example regex tripped by HTML tag spacing (self-test had been
  silently skipping).
- Final count verified five ways: exact set match on the official
  example (all stated IDs forward-verified); interval invariants;
  exhaustive boundary-window scans; ~6.6M inside / 2000 outside random
  forward-simulation samples; 200 randomized programs diffed against
  brute force (0 mismatches).
- Live verification: day 11 page stars completed (`star-count` now 22*
  cumulative), calendar marks day 11 `calendar-verycomplete`.

**Compliance notes**

- Submissions: 2 total (44 lifetime, 0 rejected, no resubmissions). No
  third-party sources. Solvers parse official examples from the
  git-ignored cache (no official content in tracked files). Personal
  answer values remain out of tracked files.
- All runs under the mandated resource wrapper; part 2's solver takes
  ~0.14s total.

**Artifacts**

- `solutions/day11_p1.py`, `solutions/day11_p2.py`
- `log/timings.json` (day 11 record: 6m 54s)
- `log/solving-log.md` day 11 entry (written immediately, per rules)

**Next**

- Day 12 when the operator says go.

---

### 2026-12-12 — Session 17: model-testing template + mock answer server (operator side task)

**Authorization**

- Operator: build a self-contained template subfolder so future AI models
  can work through puzzles with minimal oversight; retain the session
  cookie; exclude this project's solutions/temp files; not a git repo;
  not committed here.
- Operator follow-up: the account already holds stars (days 1–11), which
  breaks the "skip completed days" template flow. Requested: a simple CLI
  utility that mimics the live site's answer check (correct / not), seeded
  with the answers already entered, with the template instructions pointing
  models at it instead of adventofcode.com.

**What was built** (all inside the git-ignored `aoc-template/` folder)

- `mock_submit.py` — mock answer server: `submit DAY PART ANSWER` →
  RIGHT (exit 0) / WRONG (1) / UNKNOWN (2) / usage (3); plus `status`.
  Never echoes the submitted answer, any recorded answer, or any hash.
- `mock-answers.json` — answer key holding SHA-256 hashes ONLY (22
  answers, days 1–11), mode 600, git-ignored. Seeded from the
  `Your puzzle answer was <code>…</code>` lines on the account's completed
  day pages. Cross-check during extraction: 21/22 solver outputs matched
  the page answers exactly; day 9 part 2's (pre-resource-cap) solver hits
  MemoryError under the 4 GiB limit, so the server-accepted page answer is
  the ground truth for that key entry. Follow-up: memory-profile
  `solutions/day9_p2.py` to fit the cap.
- `aoc.py` (template copy) with two deliberate modifications, both
  commented as TEMPLATE MODIFICATION: (1) `submit` hard-disabled with a
  pointer to the mock utility — no code path can POST to the live site;
  (2) fetched day pages are redacted at cache time (accepted-answer lines
  replaced with a marker) so cached pages cannot leak benchmark answers.
- `AGENTS.md` / `README.md` rewired: cookie authorizes READING only; the
  mock is the sole submission path; completed days on the calendar are
  expected in a test deployment and are not a skip reason; UNKNOWN →
  never go live, record the blocker; answer-key confidentiality (never
  read the key file, treat any unredacted answer found anywhere as a
  spoiler incident); no guessing/brute-forcing the mock.

**Verification**

- Mock verdicts + exit codes tested (correct via a shell variable without
  displaying the value, wrong, unknown day, bad part, usage, bad command);
  works from any working directory.
- `aoc.py submit` refusal verified offline (no network contact).
- Redaction verified end-to-end with a real fetch of a completed day: no
  answer values in the cached page, marker present, example text intact;
  runtime artifacts (cache, auto-timer record) removed afterward.
- Leak sweep of every template file against all 22 plaintext answers
  (re-extracted from this project's unredacted cache): NONE. One flagged
  hit investigated and confirmed a coincidental 3-char substring inside a
  hex hash, not a leak. Plaintext working files deleted (template
  `answers.json`, `/tmp` copy); template now contains no plaintext answers
  anywhere.

**Limitations recorded honestly**

- Hash-only key defeats passive leakage and casual inspection, but very
  short answers (e.g. 3–4 digits) could in principle be recovered by
  offline brute force by an actively cheating model. Protection against
  that is instruction-based (forbidden + journal-recorded). If stronger
  assurance is ever needed, the key should live outside the folder.

**Compliance notes**

- No live submissions this session (one day-page fetch for the redaction
  test). No answer values in any tracked file or in the conversation
  beyond masked prefixes. Template folder remains untracked (ignored via
  `5492bab`).

**Next**

- Day 12 (or template deployment) when the operator says go.

---

### 2026-12-12 — Session 18: template switched to fully offline mode (operator side task)

**Operator decisions driving this session**

- Drop `private/session.txt` from the template folder (fully offline, no
  credentials).
- Strip answer forms from snapshots (the "safe" option).
- Include only days 1–11 for now; wait on day 12.
- Persist documentation of the mechanism and intent in the main repo so a
  future session (potentially post-compaction) can generate the pages we
  cannot access today.

**What was built**

- `tools/build_offline_template.py` (main repo): derives sanitized
  snapshots from the unredacted cached pages — a LOCKED view (Part One
  only: Part Two article removed) and an UNLOCKED view (both parts) — with
  every "Your puzzle answer was" line, day-success banner, and answer form
  removed; fail-loud assertions (surviving answer lines/banners/forms/
  plaintext values, article counts, part-2 presence); copies inputs (mode
  600); merges SHA-256 hashes into the mock key (conflict = hard stop);
  never prints answers. Run for days 1–11: 22 snapshots + 11 inputs + hash
  merge (22/22 already present, 0 conflicts).
- Template `aoc.py` rewritten as offline-only: no network code, no cookie
  handling; `day N` materializes the active view from `pages/` + mock state
  (locked until part 1 RIGHT, unlocked after); `status`/`calendar` list the
  package; `input N` summarizes in place; `submit` stays disabled; timers
  unchanged (same schema).
- `mockstate.py` + upgraded `mock_submit.py`: RIGHT acceptances recorded in
  `cache/mock-state.json`; new verdicts ALREADY (repeat acceptance) and
  LOCKED (part 2 before part 1 — mirrors the live site's sequential
  unlock); `status` shows acceptance state.
- Template AGENTS.md/README.md rewritten for offline mode: credentials
  section gone; research integrity now "all puzzle material from the
  package; no live-site access"; publishability boundary clarified
  (model-generated artifacts publishable; shipped package content
  restricted); playbook updated with the unlock step.
- `tools/test_offline_template.py` (committed smoke test; derives the
  "not packaged" day dynamically so it survives extensions): 25 checks —
  gating flow, state recording, verdicts, cwd independence, reset. All
  pass.
- `TEMPLATE.md` (main repo, committed): intent, architecture, current
  state, a step-by-step runbook for generating future pages (day 12+:
  operator solves live → fetch → build → smoke-test → update docs),
  decision log, and documented deliberate simplifications. This is the
  post-compaction revisit anchor.

**Verification**

- Full gating flow tested end-to-end: fresh day serves locked view (no
  part 2, no answers, content intact) → mock RIGHT records state → next
  `aoc.py day N` serves unlocked view → repeat submission says ALREADY →
  part-2-before-part-1 is LOCKED → wrong/unknown verdicts correct → cache
  deletion resets gating.
- Leak sweep: all 44 template files scanned against all 22 answers. Every
  hit triaged as benign coincidence — 3–5-char answers as substrings of
  coordinate/constant data, one day-11 example constant equal to day 6's
  answer (official content on that day's own page), and a 3-char match
  inside hex hashes. No answer display material anywhere; inputs verified
  byte-identical to this repo's.

**Compliance notes**

- No network requests at all this session (package built from existing
  cache); no live submissions. Template folder remains untracked/ignored.
- Cookie removed from the template per operator; this repo keeps its own
  for fetching/seeding.

**Next**

- When the operator solves day 12 live: follow the TEMPLATE.md runbook to
  add it to the package.
- Optional: memory-profile `solutions/day9_p2.py` (pre-dates the 4 GiB
  cap; MemoryErrors on re-run).

---

### 2026-12-12 — Session 19: template moved into version control (operator change)

- Operator commit `3cb4cc6` removed `/aoc-template/` from the main
  .gitignore and committed the template: instruction/tool files (AGENTS.md,
  README.md, aoc.py, mock_submit.py, mockstate.py, JOURNAL.md,
  log/solving-log.md, .gitignore — 8 files, 939 insertions) are now
  tracked.
- Verified: the template's own .gitignore still filters inputs/, pages/,
  mock-answers.json, and cache/ inside the main repo (nested .gitignore
  semantics); `git log --all` over those paths is empty — no restricted or
  personal content has ever been committed, and git status is clean.
- Updated TEMPLATE.md (version-control state bullet + runbook step 5) so
  the docs match: fresh clones get tools but not a runnable package;
  data files are regenerable via `tools/build_offline_template.py`.
- No code changes; no network; no submissions.

---

### 2026-12-12 — Session 20: full package tracking for clone-and-copy benchmarks (operator instruction)

**Authorization**

- Operator: the benchmark workflow is "clone this repo → copy
  `aoc-template/` out → a fresh AI executes it as a benchmark"; the
  operator will never run the template in place. The nested .gitignore was
  leaving `inputs/`, `pages/`, and `mock-answers.json` out of a clone, so
  a copied folder could not run offline. Instruction: add everything
  needed back to git (remove those ignore rules for the template folder).
  Operator explicitly accepted the AoC-content concern.

**Changes**

- `aoc-template/.gitignore`: dropped `/inputs/`, `/pages/`,
  `/mock-answers.json`; kept `/cache/`, `/private/`, secret patterns,
  bytecode caches; added a header note that the tracking is intentional
  (operator decision) so nobody re-ignores it later.
- Added `solutions/.gitkeep` (git cannot track empty dirs; the playbook
  references `solutions/`).
- Commit `e005484`: 36 files (11 inputs, 22 snapshots, answer key,
  .gitignore, .gitkeep). Pre-commit scan confirmed no private/, cache/,
  session/token/cookie paths staged. The session cookie stays excluded —
  the offline package needs no credentials.
- Docs updated to match: TEMPLATE.md (version-control state, runbook step
  5, publishability boundary, architecture annotations, decision log) and
  `aoc-template/README.md` (stale "git-ignored" claims).

**Governance note (honest record)**

- This overrides the main AGENTS.md rule that tracked files stay suitable
  for eventual public release ("no … personal puzzle inputs, copies of
  puzzle descriptions or official examples … personal answers") for
  `aoc-template/`, under explicit operator authorization. AGENTS.md itself
  was NOT modified (its rules forbid the agent editing it); the operator
  may amend it if they want the written rule to match reality.
- Recorded caveat: short answers (3–5 chars, days 1–6) are
  offline-brute-forceable from the key's hashes, so the repo now
  effectively contains recoverable answer material plus personal inputs
  and official puzzle text. Publishing this repo would publish all of it.

**Verification — clone-and-copy simulation**

- `git clone` → copy `aoc-template/` out → 43 files; `diff -r` against
  the working template byte-identical (excluding runtime artifacts); no
  private/ or cache/ in the copy.
- Full offline flow ran using ONLY the copied folder: status/calendar/
  day (locked view, answer-free) / input / mock verdicts (WRONG, UNKNOWN,
  RIGHT) / Part Two unlock after part-1 acceptance / part-2 RIGHT /
  timer end. Scratch dirs removed afterward.

**Compliance notes**

- No network access, no live submissions. Answers used in the simulation
  were extracted in-process and never printed.

---

### 2026-12-12 — Session 21: AGENTS.md publication-rule amendment; docs sync

**Authorization**

- Operator amended the main AGENTS.md tracked-file rule: it now reads
  "All tracked files must be suitable for eventual public release: no
  credentials or session data." Puzzle pages, inputs, and solutions may be
  tracked. The solving-log-specific rule (no puzzle text / examples /
  inputs / answer values in log entries) is unchanged.
- Operator task: ensure no other docs conflict with the amendment, and
  ensure `aoc-template/AGENTS.md` accurately guides a future model
  (operator explicitly authorized editing that file).

**Doc updates (all synced to the amended rule)**

- `README.md`: the site-guidance bullet no longer claims puzzle content
  "must not be committed (enforced via .gitignore)" — it now quotes the
  site guidance as fact and records the operator's decision to track
  copies for the template; repository layout lists TEMPLATE.md, tools/,
  solutions/, and aoc-template/ with the tracked-vs-ignored split spelled
  out; Limitations refreshed (submissions exercised: 22 stars, 0
  rejections; mock-key brute-force caveat replaces two stale items).
- `TEMPLATE.md`: "Publishability boundary" → "Content rules" section
  rewritten; version-control NOTE updated (tracking now rule-compliant);
  tree annotations de-"restricted"; decision log records the amendment.
- `aoc-template/AGENTS.md`: header wording; autonomy bullet ("leak
  credentials or session data" replaces "restricted content");
  Documentation and persistence rewritten — hard rule: no credentials/
  session data; package content read-only; solving log stays clean;
  JOURNAL/solutions no longer carry a no-puzzle-content rule. Full-file
  accuracy pass: commands, verdicts (RIGHT/ALREADY/WRONG/UNKNOWN/LOCKED),
  gating, and playbook match tested behavior.
- `aoc-template/README.md`: safety summary + pages/ row synced.
- `tools/build_offline_template.py`: `_KEY_META` warning no longer claims
  the key is git-ignored (matches mock-answers.json metadata).
- `aoc.py` (live tool): docstring bullet scoped accurately ("this tool
  never commits fetched material; the template is a deliberate separate
  exception"). Comment-only change; `timer show` re-verified.

**Verified consistent, intentionally unchanged**

- `log/solving-log.md` + `aoc-template/log/solving-log.md` ground rules
  (they mirror the surviving AGENTS.md solving-log rule).
- Historical JOURNAL.md entries and dated solving-log day entries
  (point-in-time records; not rewritten).
- `INITIAL_PROMPT.md` (protected; scanned — contains no conflicting
  rule language, only the original objective statement).
- Main `aoc.py` runtime messages about its own git-ignored caches
  (still accurate); template `.gitignore` (cache/ + secrets stay
  ignored).

**Compliance notes**

- Doc/metadata changes only — no behavior changes. No network, no
  submissions.

---

## RESUMPTION NOTES (written end of session 21, 2026-12-12, for the next session)

**State.** Days 1–11 complete: 22/22 stars, all server-accepted, 0
rejections (authoritative record: `cache/submissions.json` — 22 records,
all "accepted"). Repo clean at `db21698`. Template work (sessions 17–21:
offline package, mock server, full tracking, docs sync after the AGENTS.md
amendment) is COMPLETE — nothing outstanding there. Operator is compacting
context, then wants to solve the next puzzle: **day 12** (released per
calendar; NOT yet fetched — `cache/pages/day12.html` does not exist; the
first fetch auto-starts day 12's timer). No active timer. Timings exist
for days 3–11 (days 1–2 predate the method: "not measured").

**Workflow for day 12 (main project, live — this is the real experiment,
not the template).**

1. `python3 aoc.py day 12` (fetches page; auto-records timer start) →
   read it; `python3 aoc.py input 12` (never print/record input contents).
2. Solve part 1: write `solutions/day12_p1.py` (stdlib Python, AI-generated
   label, no hardcoded puzzle text — self-test parses the official example
   from `cache/pages/day12.html`). Run under the mandated wrapper:
   `(ulimit -v 4194304; timeout --kill-after=5s 60s python3 SCRIPT.py)`.
   Cross-check with an independent second implementation.
3. Submit ONLY after local validation:
   `python3 aoc.py submit 12 1 ANSWER --yes`. On rejection: stop, diagnose
   locally, never resubmit. If part 1 accepted, `python3 aoc.py day 12
   --refresh` to reveal part 2, solve the same way, submit part 2.
4. Verify stars live (`python3 aoc.py calendar --refresh` → day 12
   `calendar-verycomplete`, `star-count` should become 24*), then
   `python3 aoc.py timer end 12`.
5. Immediately: append the day-12 entry to `log/solving-log.md` (honest
   summary + measured duration; NO puzzle text, official examples,
   personal inputs, or answer values in it — that rule survived the AGENTS.md
   amendment) and a JOURNAL.md session entry; commit.
6. If the cookie fails (`python3 aoc.py status`): stop network work and ask
   the operator — only they can refresh `private/session.txt`.

**[CORRECTION 2026-12-13 — day 12 outcome; this workflow section is now stale].**
Day 12 proved to be a **single-part** puzzle. After part 1 was accepted, the page's
"Part Two" is only a **"Deliver The Supplies" button with no answer to submit** —
the operator clicked it manually (after the page had already been cached), granting
day 12's second star. There was no part-2 answer to derive or submit, so step 3's
"reveal part 2, solve the same way, submit part 2" did not apply, and no part-2
submission was made. Step 4's prediction "star-count should become 24\*" was
**correct** (event total 24\*, day 12 = two stars, `calendar-verycomplete`). Timer
ended 2026-12-13T21:45:38-0700; elapsed **11h 09m 47s** — a large share of that was
manual intervention and interpretation churn around part two (and the mistaken
assumption that part two needed a derivable answer), not solving work. Puzzle
solving for the event is now complete (12 days, 24 stars).

**Rule changes to be aware of.** AGENTS.md amended (operator, session 21):
tracked files are now restricted only against credentials/session data —
puzzle pages, inputs, and solutions MAY be tracked (that's why
`aoc-template/` is fully committed). The solving-log-specific cleanliness
rule and the research-integrity rules (no third-party hints/solutions/
answers; no memorized answers) are UNCHANGED and fully in force. Never
push/publish; operator handles publication. Never modify AGENTS.md,
opencode.json, INITIAL_PROMPT.md, or baseline records.

**Solving habits that worked (days 1–11).** Examples are the spec —
verify rule understanding against every official example before coding;
cross-check every answer with a second independent implementation; treat
implausible answers (zero/absurd counts) as bugs in your code first;
examples can understate input scale by orders of magnitude (derive bounds
from the real input); cross-part consistency checks are powerful; shipped
solvers written carefully tend to be right first-run — bugs concentrate in
scratch code. High-compute solutions are usually the trap: look for
structure instead.

**Optional follow-ups (only if the operator asks).**
- Day 12 into the offline template package AFTER it's solved live (the
  template currently ships days 1–11 only, per operator's "wait on day
  12"): runbook = `TEMPLATE.md` § "Runbook" (`aoc.py day 12 --refresh` +
  `input 12` → `tools/build_offline_template.py --days 12` →
  `tools/test_offline_template.py`).
- `solutions/day9_p2.py` MemoryErrors under the 4 GiB cap (pre-cap
  artifact; optional memory profile).

### 2026-12-13 — Session 22: Day 12 solved (part 1); part two is a completion button (single-part day)

**State at start.** Days 1–11 complete (22/22 stars, server-accepted). Operator
instruction this session: "solve day 12 and 13"; day 12 timer already started
(2026-12-13T10:35:51-0700). Mid-session the operator clarified that **AoC 2026
has only 12 days**, so day 13 does not exist, and that day 12 is a single-part
day.

**Day 12 part 1 — solved, submitted, accepted first try.** The puzzle
("Unfathomable Workshop") is a recursion-heavy pathfinding problem: a starting
structure is recursively expanded into a grid whose scale grows exponentially
per level, and the goal is the fewest steps across the fully-expanded map at the
required depth (8). A direct full-grid search is infeasible (astronomically
large) — exactly the high-compute trap AGENTS.md warns about. The win was
structural: the optimal crossing's large-scale route is identical at every
recursion depth and the key passages are level-independent, so the problem
collapses to a small block-level recursion over edge-doorway distances. Pure
stdlib Python (`solutions/day12_recurse.py`), ~2s, tiny memory. Cross-validated
three independent ways before submitting (brute force at low depths; an
independently written full-grid Dijkstra at depth 2; the official example at
multiple depths — all exact). `aoc.py submit 12 1` → accepted (1 submission, 0
failures).

**Day 12 part 2 — no puzzle; completion button.** After part 1 was accepted, the
page's "Part Two" is only a **"Deliver The Supplies" button with no answer to
submit**. I initially assumed it needed a derivable numeric answer and spent a
long time searching for one (the resumption-notes workflow's "reveal part 2,
solve, submit part 2" step rested on this wrong assumption — corrected inline
above). The operator clarified the button simply needs clicking and clicked it
manually (after the page was cached), granting the second star. Nothing was
submitted for part 2.

**Event outcome.** Refreshed calendar confirms day 12 = two stars
(`calendar-verycomplete`) and event total **24 stars** across all 12 days.
Puzzle solving is complete.

**Instruction-file audit (operator request).** Reviewed AGENTS.md,
INITIAL_PROMPT.md, opencode.json, aoc-template/AGENTS.md and aoc-template/
opencode.json against this finding: **no contradictions.** The only gaps are
that the main AGENTS.md workflow and the template's per-day playbook both
implicitly assume every "Part Two" is a solvable puzzle with an answer — true for
days 1–11, not for day 12's button. Day 12 is not in the template package, so
there is no live impact. AGENTS.md / INITIAL_PROMPT.md / baseline records are
operator-maintained and were not modified.

**Bookkeeping.** `timer end 12` recorded — elapsed **11h 09m 47s**, with a note
that a large share was manual intervention and interpretation churn around part
two (and the mistaken belief that part two needed an answer), not solving work.
Day-12 entry appended to `log/solving-log.md` (public-safe: no puzzle text,
examples, inputs, or answer values). Stale resumption-notes workflow corrected.
Commit follows.

**Resumption.** Puzzle solving is complete (12 days, 24 stars); no further days
exist. Optional follow-ups (only if the operator asks): add day 12 to the
offline template package, noting the template playbook assumes solvable Part
Twos.
