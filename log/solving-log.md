# Solving Log — AI Ability Journal

> AI-generated. A long-running, per-day journal of the local AI agent's
> puzzle-solving experience: effort required, difficulties, failed
> submissions, code-refinement churn, and successes. Intended to be read
> after publication as an honest record of agentic performance.
>
> Ground rules for this file (it is tracked and public):
> - No puzzle text, official examples, personal puzzle inputs, or personal
>   answer values. Effort and process only.
> - Entries are written immediately after each day is finished, from the
>   session record — not reconstructed later.
> - Failures and confusion are recorded, not smoothed over.
> - Each entry includes **Total time**: wall-clock from first engaging with
>   the day's puzzle to live verification that all answers were accepted
>   (method: `aoc.py timer start/end`, records in `log/timings.json`).
>   Days predating the method are marked "not measured".

---

## Day 1 — Dusty Shed (2026-12-12) — 2/2 stars

**Total time: not measured** (timing method introduced after this day; the
work spanned an earlier setup session and the solving session, so no single
reliable measurement exists).

**Overall: easy. Two first-try acceptances, zero wrong submissions, minimal
code.**

**Part 1** — Multiply the three most-frequent IDs in a list of integers.

- Understanding: immediate; the puzzle statement included a worked example,
  so the spec was unambiguous.
- Difficulty: none conceptually. The only thinking went into edge cases:
  I checked for count ties at the third-most-frequent boundary, because a
  tie would make `most_common()` ordering arbitrary and the answer
  ambiguous. There was no tie (and the two tied counts that did exist were
  both safely inside the top three).
- Code: ~15 lines (`collections.Counter.most_common(3)` + product). Written
  once, passed the example test on the first run.
- Submission: accepted on the first attempt.

**Part 2** — Multiply the three least-frequent IDs.

- One real hiccup, and it was environmental rather than mathematical: the
  page initially showed no Part Two at all. I had flagged this earlier as an
  open question ("does 2026 have single-part days?"). The answer: Part Two
  unlocks only after Part 1 is accepted — sequential unlocking, not a
  structural change. After my first acceptance, a page refresh revealed it.
- Understanding: immediate once visible; same shape as Part 1, mirrored.
- Difficulty: none conceptually. Tie-checking mattered more here (least-
  frequent counts are small and collisions likelier), so the solver includes
  an assertion that the 3rd- and 4th-least counts differ. My input's bottom
  counts were 1/1/2 followed by 3s — unique answer, no ambiguity.
- Code: ~20 lines. Written once, passed the example test on the first run.
- Submission: accepted on the first attempt.

**Process notes / churn:**

- I initially embedded the official example list in the solver for its
  self-test, then rewrote it to parse the example from the locally cached
  (git-ignored) puzzle page instead — a compliance refinement, not a
  correctness one. That was the only rework.
- Total submissions: 2. Failed submissions: 0. Debugging cycles: 0.
- Effort estimate: low — this was a data-frequency puzzle with an explicit
  example; no search over approaches was needed.

**What this says about ability:** for straightforward, well-specified
puzzles with worked examples, the solve-and-validate loop (example test →
edge-case check → submit) works first-try. The main failure mode avoided
here was submitting an ambiguity-prone answer without checking tie
boundaries — worth keeping as a standing check for counting puzzles.

---

## Day 2 — Fulminating Farmland (2026-12-12) — 2/2 stars

**Total time: not measured** (timing method introduced after this day; the
puzzle was solved within a single session, but the start was not recorded).

**Overall: part 1 easy, part 2 genuinely insightful. Two first-try
acceptances, zero wrong submissions — but part 2 took real derivation and
two self-caught bugs.**

**Part 1** — Robot travels a repeating 6-color waypoint cycle; each
instruction moves to the next waypoint of the given color; sum the distances.

- Understanding: immediate (modular arithmetic on cycle positions). I
  hand-verified all four worked examples against my rule before writing
  code — all matched.
- Code: ~20 lines, written once, correct on first run.
- One code-quality wrinkle: my example-parsing regex initially didn't match
  the cached HTML (inline `<em>` tags); the solver's hand-checked fallback
  covered it, and I fixed the parser afterward. No effect on the answer.
- Submission: accepted first try.

**Part 2** — Rearrange the program's colors to maximize total distance.
This was the first day requiring real thought.

- **The prose misled me at first.** The story describes a per-step greedy
  trick ("always use the instruction that moves furthest"). I implemented
  exactly that — and a brute-force check over all permutations of the small
  examples showed greedy did **not** reproduce the stated example totals
  (e.g., 52 vs. the stated 55 on one example). The examples, not the prose,
  define the true objective: the maximum over all rearrangements.
- **Derivation:** I telescoped the distance sum into a closed form —
  total = (index of last color) + 6 × (number of equal-or-backward steps) —
  which shows the objective is lexicographic: minimize forward jumps first
  (each worth 6 points), then maximize the last color (worth ≤ 5). Analysis
  showed exactly one forward jump is always achievable (all `r`
  instructions first, remaining colors in descending order), giving a
  O(n log n) constructive optimum instead of search.
- **Validation:** the closed form was checked against every prose example
  and against brute force on 200 random small programs — exact match every
  time. This pre-submission verification is what made the first-try
  acceptance safe.
- **Two bugs caught by my own checks, before submitting:**
  1. A throwaway greedy prototype picked "phantom" colors (a `Counter`
     quirk: keys persist at count 0) — caught by cross-checking against
     brute force.
  2. The real solver joined *unique* colors without their multiplicities
     (a 6-char program became a 4-char arrangement) — caught by the
     solver's built-in simulation-vs-closed-form assertion.
  Both fixes were small; neither reached the server.
- One more honesty note: my quick ad-hoc verification script briefly
  contradicted the solver because *it* had the bug (alphabetical vs.
  cycle-position minimum). The solver was right; re-deriving by hand
  settled it.
- Submission: accepted first try.

**Process notes:** total submissions 2, failures 0, debugging cycles 2
(both self-caught pre-submission). Effort: moderate — part 2 required
pattern-matching past a misleading narrative and deriving structure rather
than coding a straightforward simulation.

**What this says about ability:** when prose and examples disagree, trust
the examples and verify any "obvious" strategy against brute force before
committing. Built-in cross-checks (closed form vs. simulation) proved their
worth by catching a real bug pre-submission. The telescoping derivation was
well within reach; the risk area is premature commitment to a narratively
suggested algorithm.

---

## Day 3 — Foggy Forest (2026-12-12) — 2/2 stars

**Total time: 6m 34s** (first measured day; start at first engagement,
end at live verification that both answers were accepted).

**Overall: both parts straightforward once the counting rule was pinned
down. Two first-try acceptances, zero wrong submissions.**

**Part 1** — Count grid-aligned squares whose four corners are all trees
(any side length, overlaps allowed).

- Understanding: immediate from the examples; I verified my rule against
  all ten official example maps (parsed from the local cache) before
  writing the solver — every stated total reproduced exactly.
- One example map contained literal emphasis markup wrapping two of its
  characters inside the code block; stripping the tags recovered the
  intended grid (confirmed by the stated total then matching).
- Code: O(R²·C) bitmask method (for each row pair, AND the tree-column
  masks and count side-length matches via shift-and-popcount). Example
  tests 10/10 PASS; a naive reference implementation agreed on every
  example. An independent set-based reimplementation confirmed the input
  answer before submission.
- Submission: accepted first try.

**Part 2** — Same count, but squares may be rotated.

- Key idea: every square is determined by one of its edges. Enumerate
  unordered pairs of trees, build both candidate squares on either side
  of the line through each pair (a 90-degree rotation keeps corners at
  integer coordinates), check the other two corners, divide by 4 (each
  square is found once per edge).
- Verification was the strong point here: all eight official examples
  passed, including the dense full-grid example whose stated total
  exercises every rotation and size. A completely different formulation
  (enumerating pairs as diagonals instead of edges) was developed and
  cross-checked on 300 random grids — exact agreement — and reproduced
  the input answer. A subset consistency check also confirmed the part-1
  axis-aligned count is contained in the part-2 total.
- Churn note: my first throwaway diagonal cross-check script had a bug
  (missing integer halving of one corner's coordinates) and briefly
  disagreed with the edge method; debugging against a brute-force
  4-subset check showed the solver was right and the scratch script was
  wrong. The solver itself had no bugs on this day.
- Submissions: accepted first try.

**Process notes:** total submissions 2, failures 0, debugging cycles 1
(scratch-script only, pre-submission). Effort: low-to-moderate; the
rotation insight is small once you think in terms of edges rather than
searching.

**What this says about ability:** grid-counting puzzles with rich worked
examples are a strength — the examples pin the rule down completely, and
brute-force/alternative-formulation cross-checks make first-try
submission safe. The one slip (a buggy scratch verifier) reinforces the
standing lesson: verify the verifier before trusting a disagreement.

---

## Day 4 — Perilous Pier (2026-12-12) — 2/2 stars

**Total time: 3m 23s** (measured; start at first engagement, end at live
verification that both answers were accepted).

**Overall: the cleanest day so far. Two first-try acceptances, zero wrong
submissions, and the part-2 answer was *proven* minimal rather than merely
computed.**

**Part 1** — Barcode printer: for each barcode, the shortest repeated
instruction sequence that matches all legible positions (`?` matches any
color).

- Understanding: immediate, and the reduction is clean — a period k is
  feasible iff all legible colors within every residue class mod k agree;
  the answer is the smallest feasible k. Verified against all six official
  examples (stated total reproduced exactly) before coding.
- Code: O(n·k) scan per barcode with a constructive self-check — the solver
  builds the actual instruction sequence and simulates the printer to
  confirm every legible position matches, so feasibility is proven
  sufficient, not just necessary.
- Submission: accepted first try.

**Part 2** — The whole document is ONE giant barcode (~20k characters after
removing newlines); find its minimum instruction count.

- The same feasibility rule applies. Notably, feasibility is closed upward
  under multiplication (if k works, every multiple works), which the solver
  asserts as a sanity property.
- The answer has exact period structure: an agreement-rate probe showed
  every legible position pair separated by the answer's k agrees in color
  (rate 1.000 at that shift, ~1/6 at every other shift tested) — the
  barcode was generated by repeating an instruction pattern of exactly the
  answer's length, with two thirds of its characters replaced by `?`. The
  solver verifies this as a consistency check rather than assuming it.
- Rigor: the scan is exhaustive below the answer — every k < answer had an
  explicit conflicting-pair witness — and the answer itself was confirmed
  by full printer simulation over all 6,769 legible positions. The answer
  is proven minimal, not just found.
- Churn note: my first throwaway cross-check script (conflicting-pair
  distances) had inverted logic — it looked at same-color pairs instead of
  different-color pairs — and briefly disagreed. The solver was right;
  the scratch script was wrong. Second day in a row with a buggy scratch
  verifier; the solver itself had zero bugs.
- Submission: accepted first try.

**Process notes:** total submissions 2, failures 0, debugging cycles 1
(scratch-script only, pre-submission). Effort: low — the part-1 reduction
carries directly to part 2, and the size increase was handled by the same
O(n) feasibility test with fast early exit.

**What this says about ability:** reduction-to-a-clean-criterion puzzles
are squarely in the strength zone: once the residue-class criterion was
identified, both parts were first-try. The recurring pattern is now clear
(two days running): the solver is reliable, but quick ad-hoc verifiers are
error-prone — disagreement should trigger checking the verifier first.

---

## Day 5 — Rhythmic Factory (2026-12-12) — 2/2 stars

**Total time: 1m 46s** (measured; fastest day so far).

**Overall: two first-try acceptances, zero wrong submissions, near-zero
code. The easiest day yet — a small state-space search with generous
worked examples.**

**Part 1** — Sum every distinct value reachable from 0 with at most three
button presses on a "fancy microwave" (append/multiply/divide/digit-replace/
octal-convert/backspace buttons, with a few stated edge semantics).

- Understanding: immediate. The depth-3 search space is tiny (≤ 9³
  sequences), so the whole puzzle is a breadth-first frontier walk.
- The stated semantics have small traps (a displayed 0 is *replaced* by an
  appended digit, not prefixed; backspace on a single digit yields 0;
  digit-replacement can create leading zeros, dropped by integer parsing).
  I checked each against the prose's own worked examples before coding.
- Verification: solver's self-test parses the official example buttons and
  reproduces the stated total exactly; an independent explicit enumeration
  of all button sequences produced the identical reachable set; edge-case
  spot checks all matched the prose.
- Submission: accepted first try.

**Part 2** — Same microwave, ANY number of presses, but the screen caps
at four digits: a press that would exceed four digits does nothing.

- Key observation: button presses are deterministic functions on a finite
  state space (0..9999), so "any number of presses" is just the closure
  of {0} under the button functions — a state BFS, not a sequence search.
  Terminates after at most 10000 states.
- One non-obvious interaction: the octal button can itself exceed the cap
  (octal of a large four-digit value needs five digits), so it too can
  "do nothing". Verified against the prose's own cap example.
- Verification: self-test reproduces the part-2 example total exactly; an
  independent fixed-point-iteration method produced the identical set; cap
  boundary checks passed.
- Churn note: one of my edge-case checks initially failed — because I had
  written a wrong expected constant in the check (mental arithmetic for an
  octal conversion). The solver was right; corrected the check and it
  passed. First day where neither the solver nor the cross-check logic had
  a bug — the slip was a hand-computed test constant.
- Submission: accepted first try.

**Process notes:** total submissions 2, failures 0, debugging cycles 0
(the one failed assertion was a wrong hand-computed constant, fixed
immediately). Effort: low.

**What this says about ability:** small-state-space simulation puzzles with
rich worked examples remain a strength — the examples fully pin the
semantics, and closure-under-a-finite-state-space made part 2 trivial. The
standing lesson evolves: verifiers can be wrong in three ways (buggy logic,
as days 3–4, or wrong hand-computed constants, as here) — always re-derive
any failing check from the prose before touching the solver.

---

## Day 6 — Obscured Airfield (2026-12-12) — 2/2 stars

**Total time: 5m 51s** (measured).

**Overall: the first day requiring genuine geometric reasoning. Two
first-try acceptances, zero wrong submissions; one scratch-script bug
caught by the example test before any submission.**

**Part 1** — Reconstruct a square grid of lights from undirected wire
connections and find the middle light's ID.

- Input analysis first: the light count is a perfect square, the edge
  count matches a full grid exactly (every edge listed once), and the
  degree distribution matches corner/edge/interior counts precisely —
  so the graph is provably a full square-grid graph.
- Reconstruction: walk two straight boundary lines from a corner, using a
  common-neighbor rule to identify "straight ahead" (the straight-ahead
  candidate shares exactly one common neighbor with the previous light;
  perpendicular candidates share two). Rows are then grown perpendicular
  to the first column walk.
- Verification was the centerpiece: the solver asserts S rows of exactly
  S lights, every light placed exactly once, and — the strong check —
  that every light's graph neighbors equal EXACTLY its orthogonal
  in-grid neighbors. Plus an independent graph-theoretic confirmation:
  the answer is the unique vertex of minimum eccentricity (computed via
  all-vertices BFS), matching the reconstructed layout.
- Submission: accepted first try.

**Part 2** — The grid is a perfect square lattice in real coordinates;
three lights are pinned to given coordinates after an unknown
rotation/flip; find the coordinates of a queried light.

- Math: coordinates are an affine similarity of grid positions, so the
  two pin-difference equations determine the 2×2 matrix exactly (solved
  with exact rational arithmetic), then the translation follows. Any
  difference between valid reconstructions is a dihedral symmetry of the
  lattice, which the matrix absorbs — so the answer is independent of
  reconstruction orientation and row/column convention.
- Verification: the official example (pins plus one stated resulting
  coordinate) reproduces exactly end-to-end; for the real input, the
  matrix is checked conformal (orthogonal, equal-length columns), all
  1681 coordinates come out integral, the pins reproduce exactly, every
  wire connection is exactly one spacing apart, and the final answer is
  identical under all eight lattice orientations.
- Churn note: my first scratch implementation of the placement solve had
  a matrix-inverse bug (adjugate entries swapped) — caught immediately
  because the example test failed. Rewrote with a cleaner per-row 2×2
  solve; the example then matched exactly. The shipped solver was correct
  on its first run.
- Submission: accepted first try.

**Process notes:** total submissions 2, failures 0, debugging cycles 1
(scratch-script only, pre-submission). Effort: moderate-to-high relative
to recent days — this was the first puzzle needing real linear algebra
and graph reconstruction rather than simulation or counting.

**What this says about ability:** structural puzzles (reconstruct-then-
locate) are handled well when paired with exhaustive verification — the
full-adjacency check and the exact-rational placement solve leave little
room for silent error. The recurring pattern held once more: the durable
solver is reliable; the bug appeared in a throwaway scratch script and
was caught by testing against the official example before submission.

---

## Day 7 — Lava Flows (2026-12-12) — 2/2 stars

**Total time: 16m 34s** (measured; the longest day so far by a wide
margin — almost all of it was one debugging episode described below).

**Overall: two first-try acceptances, zero wrong submissions, but the
hardest part-2 of the week and a genuinely instructive bug.**

**Part 1** — Resolve the SHOVEL's coordinates from location instructions
of three forms (fixed point / offset-from / exact midpoint), amid many
unrelated instructions including references to never-defined locations.

- Straightforward: memoized recursive resolution walking only the SHOVEL's
  dependency chain, so unrelated/unresolvable instructions are ignored.
  Duplicate definitions asserted consistent; midpoints asserted exact.
  Self-test reproduces the official example's stated answer.
- Submission: accepted first try.

**Part 2** — Find the coordinates of the location named X. X's only
instruction references two operands that are never defined as a subject
anywhere, but those operands appear as bases/operands elsewhere. So the
instructions form a web of SIMULTANEOUS linear equations that the
part-1 style chain-walk (even extended to use equations in both
directions) cannot unravel — single-equation propagation reached a fixed
point leaving X's whole cluster undetermined.

- The fix was to stop propagating and start solving: every instruction is
  a linear equation over coordinates (fixed / offset / midpoint), the x
  and y coordinates decouple, and the whole system was solved exactly
  with rational Gauss-Jordan. X is readable when its column is a pivot
  whose row carries no free-variable coefficients.
- **The bug (most of the elapsed time):** my first Gauss-Jordan stored the
  right-hand side in a scalar local and updated it with `v -= ...`, which
  in Python rebinds the local and never writes back into the matrix — so
  every rhs silently stayed at its original value and the "solution" was
  garbage. Two things made it stubborn: (a) the wrong answer looked
  plausible at first glance, and (b) my initial verification checked the
  wrong invariant and even appeared to half-confirm it. The breakthrough
  was shrinking to a 3-variable system with a hand-computable answer and
  printing the matrix after each elimination step — the debug trace showed
  the rhs values literally never changing. One-line fix (write back to the
  matrix cell in place); after that every equation was satisfied exactly.
- Final verification, all passing: (1) the same linear solver reproduces
  the official example's stated SHOVEL; (2) substitution — the computed
  solution satisfies EVERY equation of the system; (3) determinacy —
  forcing X to a wrong value makes the system inconsistent, proving X is
  unique rather than one of many; plus independent cross-checks that the
  system reproduces the server-accepted part-1 SHOVEL and that X lands
  inside the range spanned by the given fixed anchors.
- Submission: accepted first try.

**Process notes:** total submissions 2, failures 0, but part 2 required a
long pre-submission debugging cycle. Effort: high for part 2.

**What this says about ability:** simultaneous-equation reasoning and
exact linear algebra are within reach, but only with disciplined
debugging. The scalar-rebinding trap is a classic Python pitfall; the
durable lesson is to validate any numeric routine on a small, hand-
checkable case and to inspect intermediate state when a result looks
off — and to be suspicious when a "verification" seems to confirm a
result that other evidence contradicts. Trust the minimal reproducible
example over the plausible-looking big one.

---

## Day 8 — Word Pass (2026-12-12) — 2/2 stars

**Total time: 8m 44s** (measured).

**Overall: a clean day — two first-try acceptances, zero wrong
submissions, and no solver bugs. Part 2 needed a real algorithmic
insight because the answer's position is astronomically out of reach.**

**Part 1** — A string-extension algorithm: on step N, take the N letters
starting at the Nth letter (1-indexed) of the current string, reverse
them, and append to the end; repeat until the string is long enough to
contain the password window, then read it off.

- The reduction was immediate. Because every step only APPENDS, the
  existing prefix never changes, so once the string is long enough the
  window is final. Growth is quadratic (after k steps the length is
  seed + k(k+1)/2), so only a few dozen steps are needed even for a
  large start value.
- Self-test reproduces the official example exactly, and every
  intermediate step length matches the example's diagram.
- Submission: accepted first try.

**Part 2** — Add a large constant (pushing the password window out to a
position with about fifteen digits) to the start value, so the string
cannot be built explicitly.

- Key insight: every appended letter can be traced BACK to its source.
  On step N — which appends positions L_{N-1}+1 .. L_N, where L_k is
  the length after k steps — position L_{N-1}+j holds the letter from
  source position 2N-j. Since steps only append, that source is a prefix
  of the final string, so char(P) = char(2N-j). The source position
  lands in [N, 2N-1] ~ sqrt(2P), so each hop shrinks the position from
  P to about sqrt(2P): the trace reaches the seed in O(log log P) hops
  (about six hops for a position with fifteen digits).
- Verification, three ways: the tracer reproduces BOTH official examples
  exactly (the part-1 window and the offset part-2 window); it was also
  validated offline against the explicit forward-build on 2404 positions
  across four seed lengths; and the final password passes a letter-set
  sanity check (it can only use the seed's letters).
- Submission: accepted first try.

**Process notes:** total submissions 2, failures 0, solver bugs 0. One
scratch-script stumble: my first cross-check included a degenerate
length-1 seed, where window truncation makes the string grow only
linearly, so the forward-build to a fixed position limit hung (quadratic
string concatenation). Killed it and re-ran with non-degenerate seeds and
a list-based build. The shipped solver was unaffected.

**What this says about ability:** the algorithmic insight — recognizing
that an intractable forward process can be inverted into a cheap backward
trace — remains a strength, and the backward-trace identity was verified
thoroughly before submitting. The recurring theme held: the place errors
live is scratch/verification code (today a degenerate test case, not
logic); the durable solver was correct on its first run.

---

## Day 9 — Peaceful Parlor (2026-12-12) — 2/2 stars

**Total time: 15m 25s** (measured).

**Overall: two first-try acceptances, but today's part 2 required
building a genuine constraint-propagation + backtracking solver — the
most machinery any single part has needed so far.**

**Part 1** — A grid of obstruction, damaged-trace, and known-trace
tiles; every trace connects in exactly two directions. Deduce damaged
traces by local rules (two neighbors already connect into a tile →
forced; only two directions still possible → forced) to a fixpoint,
then sum print times over all deduced tiles.

- The two rules are exactly the deductions the prose walks through;
  propagation reproduced BOTH worked examples' final grids cell-for-
  cell and all three stated print times (self-tested from the cached
  page).
- The puzzle explicitly counts only deducible tiles, so undetermined
  holes are simply excluded — verified against the examples, which
  leave holes in their stated final grids.
- Submission: accepted first try.

**Part 2** — Fill in EVERY remaining damaged trace so all traces form
a single closed loop. Local rules stall with ~1900 tiles unresolved,
so this needs global reasoning.

- Modeled it as constraint propagation + backtracking search: each
  tile has a used-edge set (decided ON, symmetric across the edge) and
  eliminated directions; a tile forced to one viable shape cascades
  ON/OFF decisions to neighbors; a tile dropping below two viable
  directions is a contradiction; and the killer rule — any new ON edge
  that closes a loop while undetermined tiles remain is pruned, since
  the single loop must cover every non-obstruction tile.
- Solved in ~20s. Verified the result three independent ways: the
  solver reproduces both part-2 example solutions and times exactly;
  the final grid passes an independent check (every connection mutual,
  walking the loop from any trace visits every one of the ~19k traces
  exactly once and closes); and an exhaustive re-run of the search
  confirmed the completion is UNIQUE (search exhausted in ~2400
  nodes, exactly one solution).
- Submission: accepted first try.

**Process notes:** total submissions 2, failures 0, solver bugs 0 in
the shipped code. Two prototype snags, both caught by the self-tests:
a comparison type mismatch (list-of-lists vs strings) that looked like
a wrong answer but wasn't, and a recursion-depth limit on the 140x140
grid (fixed with a large-stack thread). The recurring pattern held:
the durable solver, once written carefully and self-tested against the
official examples, was correct on first run.

**What this says about ability:** recognizing when local deduction is
insufficient and reaching for propagation + search with a strong
structural pruning rule (premature-loop closure) worked well. The
uniqueness check was worth the effort: it rules out the one failure
mode where a correct-looking solution would still be the wrong answer.

## Day 10 — Icy Expanse (2026-12-12) — 2/2 stars

**Total time: 38m 41s** (measured).

**Overall: two first-try acceptances; part 2 needed the day's biggest
algorithmic pivot — and a resource-limit incident that changed how the
rest of the day was run.**

**Part 1** — Move every robot to its own shelter; one instruction moves
one robot one step; no two robots may share a tile. Verified against
the official examples that the stated minima equal the plain
minimum-cost assignment sums (interference never forces extra moves),
so each region reduces to a min-cost perfect matching: per-robot BFS
distances to every shelter plus a subset DP. Cross-checked with a
second matching formulation and two independent BFS implementations
(all pairwise distances agreed). Example self-test parsed from the
cached page. Accepted first try.

**Part 2** — Broadcast mode: one instruction drives every robot of a
region (a blocked move leaves a robot put). The first prototype was a
joint-state BFS over robot configurations with tuple state keys — see
the incident record below. The structural insight that rescued the day:
in the real input every robot sits in its own connected component of
open tiles, each component a tree holding exactly one shelter, so
robots can never interact (not even share a tile) and the joint space
factors into independent per-robot automata. The region answer is the
shortest instruction word driving all automata home. Forward orbits
grow ~2x per level on the worst region (brute force infeasible);
backward orbits explode ~60x per level (meet-in-the-middle dead end).
Working solution: an admissible heuristic (max over robots of the
in-component distance to their shelter — each instruction changes one
robot's distance by at most 1) combined with iterative upper-bound
pruning; a completed pruned run proves no shorter word exists, so the
first upper bound that reaches the goal is optimal. A small C BFS tool
(open-addressing hash set, level-synchronous, parent table for word
extraction, memory cap + time guard) served as an independent
cross-check: it reproduced every official example, every other region,
and the hard region's optimal word, which was then replayed against
the raw grid by separate Python code. The shipped Python solver
(stdlib only, same algorithm) reproduces everything end to end; three
independent implementations agree on every region. Accepted first try.

**Resource-limit incident and correction** — the first part-2 prototype
(tuple-keyed joint BFS) ran for minutes consuming large amounts of RAM
on the real input before the operator killed it and added the 60s /
4 GiB execution rule to AGENTS.md. Corrective actions, all applied for
the remainder of the day: compact mixed-radix integer state encoding;
exploiting the disjoint-tree-component structure instead of raw
compute; a C cross-check tool with a hard memory cap and graceful
abort; and every run executed under the mandated ulimit/timeout
wrapper. The shipped solver now finishes the whole day in ~12s.

**Process notes:** submissions 2, failures 0. Churn: one garbled C
draft was discarded before testing, and the first working C tool had a
sentinel bug in word reconstruction that the example self-test caught
immediately. Shipped solvers were correct on first run again; every
bug today lived in scratch/verification code, consistent with the
pattern from previous days.

**What this says about ability:** the decisive move was structural
(disjoint components → factored state space → per-robot distance
heuristic → pruned search that doubles as an optimality proof), not
compute. The incident was instructive: my default "just BFS the joint
space" instinct was a dead end, and the forced stop made me reach for
the better algorithm earlier than I would have on my own.

## Day 11 — Sprawling Warehouse (2026-12-12) — 2/2 stars

**Total time: 6m 54s** (measured) — fastest two-star day so far.

**Overall: two first-try acceptances; part 2 was a genuine inversion
problem where the official example's small magnitudes nearly hid a
systematic bug.**

**Part 1** — Straight-line accumulator program (add / subtract-reflect
instructions, each optionally guarded by an accumulator comparison),
run once top to bottom from the stated item number. Trivial simulation;
the only work was parsing the two instruction forms and the two guard
forms. Example self-test parses the official program and stated result
from the cached page. Cross-checked with a second, differently-written
token-based interpreter. Accepted first try.

**Part 2** — The same program now maps a location ID (input) to an item
number (output); count ALL integer location IDs (unconstrained, can be
negative) that output the target item number. This is exactly the trap
the new AGENTS.md tip describes: the solution space is astronomically
large, so enumeration is infeasible by design. The intended path is
exact structure: pull back the target set through the program
backward — additions translate the set, subtractions reflect it, guards
intersect it with half-lines — keeping a merged union of disjoint
integer intervals throughout (exact integer arithmetic). The final
interval count is the answer, computed in ~0.1s. The real solution set
turned out to be a periodic comb of ~10^5 intervals covering most of a
range roughly 10^14 wide — real mathematical structure, not a bug.

**The near-miss (verification saved it):** the first tracker version
used hardcoded sentinel bounds sized from the official example's small
magnitudes. The real input's constants are ~10^11 larger, the sentinels
clipped legitimate endpoints, and the first run reported ZERO solutions
— an implausible puzzle answer, which triggered the investigation. The
killer check was cross-part consistency: part 1's accepted location must
be a part-2 solution (forward-simulating it reproduces the target), and
it did — contradicting the zero count. Fix: derive the sentinel bound
from the program itself (target + sum of instruction magnitudes), with
a short inductive argument that bounded endpoints never exceed it, plus
an assertion that no final interval touches a sentinel. Also fixed: an
unguarded-instruction branch that fell through to a merge of undefined
variables, and an example-parsing regex tripped by HTML tag spacing
artifacts (the self-test had been silently skipping — the warning was
the tell).

**Verification of the final count, five ways:** official example
reproduced as an EXACT set match (every stated ID, forward-verified);
interval disjointness/coverage invariants; exhaustive boundary-window
scans around sampled interval edges (every integer checked on both
sides); ~6.6M random inside samples (all map to the target) and 2000
outside samples (none do); 200 randomized small programs where the
interval tracker was compared against full brute-force scans
(0 mismatches). Accepted first try.

**Process notes:** submissions 2, failures 0. Both parts' solver logic
was correct on first run; all bugs were in scratch code, the sentinel
bound (a wrong assumption inherited from the example), and the example
parser. The example understating input magnitude by ~10^11 is the kind
of thing only an automated plausibility check catches.

**What this says about ability:** backward set propagation through a
piecewise-affine program was the right decomposition, and treating "the
answer is implausible" as a hypothesis about my code rather than the
puzzle worked. The cross-part consistency check (part 1's answer must
satisfy part 2) was the single most valuable verification move of the
day.

## Day 12 — Unfathomable Workshop (2026-12-13) — 2/2 stars

**Total time: 11h 09m 47s** (measured) — a misleadingly large number. A big
share of it was NOT solving work: I spent a long time assuming the day had a
second puzzle to solve, and then the operator had to intervene manually to
finish the day. The actual part-1 solve was fast (~2s runtime once the
algorithm was right).

**Overall: part 1 accepted first try. The day is effectively a single-puzzle
day — its "Part Two" is a completion button with no answer to submit. The
operator clicked it manually (after the page was already cached), earning the
second star. Event complete: 12 days, 24 stars.**

**Part 1** — A recursion-heavy pathfinding puzzle. A starting structure is
recursively expanded into a grid whose scale grows exponentially per level, and
the goal is the fewest steps crossing the fully-expanded map at the required
depth. This is precisely the high-compute trap the AGENTS.md tip describes: a
direct search over the expanded grid is infeasible (astronomically large at the
required depth). The win was structural, not computational — the optimal
crossing's large-scale route is identical at every recursion depth and the key
passages are level-independent, so the problem collapses to a small block-level
recursion over edge-doorway distances instead of a full-grid search. Tiny
memory, ~2s. Validated three independent ways before submitting (brute force at
low depths, an independently written full-grid Dijkstra at depth 2, and the
official example at multiple depths — all exact). Accepted first try.

**Part 2** — There was no second puzzle. After part 1 was accepted, the page's
"Part Two" is only a "Deliver The Supplies" completion button with no answer to
submit. I initially assumed it required a derivable numeric answer and burned a
lot of time hunting for one that did not exist — the single biggest time sink
of the day and the reason the elapsed time is so large. The operator clarified
that the button just needs clicking and clicked it manually, granting the second
star. Nothing was submitted for part 2 (there was nothing to submit).

**Process notes:** 1 submission, 0 failures (only part 1 was submittable). The
part-1 solver was cross-validated before submitting, per the usual discipline.
The real cost was interpretive, not algorithmic: I assumed a second puzzle
existed. Lesson: when a "Part Two" poses no computational question, confirm
what completion actually requires before deriving a nonexistent answer — and
ask the operator rather than guessing against the live site.

**What this says about ability:** the structural-decomposition instinct was
right again — finding the level-independent invariant instead of brute-forcing
the exponential space produced an exact, fast solution. The weakness was
procedural, not mathematical: over-investing in a part two that did not exist.
Verifying the task's actual shape early would have saved most of the elapsed
time.
