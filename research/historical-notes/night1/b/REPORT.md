# Night1/b: wild ideas for a machine that grows itself. All ideas are PROPOSALS.

## Short answer
No breakthrough. Both real tests FAILED their pass lines. One small real signal in each.

## Ideas (full text: IDEAS.md)
| # | idea | already exists? |
|---|------|-----------------|
| 1 | Almost-rules: machine finds "this is nearly always true", the exceptions are its own tasks | mostly yes (Engler "deviant behaviour", DIDUCE, mined metamorphic relations) |
| 2 | Write changes as behaviour ("WHEN input is .. THEN answer is ..") instead of code | parts (Nopol, SemFix, Angelix, runtime enforcement) |
| 3 | Grow a repo again from nothing, one test at a time = free lessons | pieces exist; the combination I did not find |
| 4 | Stock market of tiny concept agents | yes (Baum's Hayek machine) |
| 5 | The right value is already inside the wrong run; just rewire | close (value replacement, angelic debugging) |
| 6 | Several rebuilds quarrel, the old program answers | yes (differential testing) |
| 7 | Poke the running program everywhere, learn what each poke does | largely yes (mutation fault finding) |
| 8 | Breaker vs fixer self-play | yes (Self-Play SWE-RL 2025, Anchored Self-Play 2026) |
Web check was quick; "not found" does not mean it does not exist.

## Test A (idea 1), real bugs from bd3. Pass lines written first: PASS_LINES.md
381 bugs picked (max 3 per repo), 363 run, 245 testable (117 had nothing loadable, 1 error, 18 too slow, not run).
| | result | needed | verdict |
|---|---|---|---|
| bugs where the real fix repairs an almost-rule | 13/245 = 5.3% | 15% | FAIL |
| same, backwards (control) | 6 bugs | fix side 3x bigger (got 2.2x) | FAIL |
| without the crash rule | 11/245 = 4.5% | 10% and 3x | FAIL |
- The signal is not zero (only-forward 10 vs only-backward 3, p=0.046), but small.
- Hand look at all 13 (up to 2 examples each): 6 clearly the real bug (color-string repeated calls giving
  different answers; Color(null) crash; three mime-types fixes; parse-entities), 3 likely (is-glob, extend,
  wrap-ansi), 4 unclear or no (anymatch, node-fetch, check-error, d3-format). So at most 9/245 = 3.7% real.
- 330 almost-rules were found in old code; the real fix repaired 28 of them (8.5%). The rest: unknown, many are surely intended.
  So as a task maker alone it is very noisy.

## Test B (idea 2), same runs
| | result | needed | verdict |
|---|---|---|---|
| fuzz inputs see any behaviour change | 60/245 (24%) | - | - |
| judgeable (3+ changed inputs) | 44 | - | - |
| change fits one WHEN + one THEN | 10/44 = 22.7% | 30% | FAIL |
| random control | 0.5% | 3x below | pass |
| over all testable bugs | 10/245 = 4.1% | (J1 code edits: 8%, other bug set, other measure) | not better |
- Looking at the 10: it is even weaker. Several WHENs just memorise one exact input (postgres-date, css-tree,
  string-length), and most THENs are "a new fixed value", which still has to be invented.
  Clearly meaningful ones are very few (validate-npm "starts with -" is a good one).

## What this teaches
- Free self-made inputs mostly do not even reach the changed behaviour (3 of 4 bugs). Finding the right inputs
  is the first wall for any self-play on running code.
- Execution is a free judge of "did behaviour change", not of "which behaviour is right". Self-made tasks need
  a source of the wish; running code alone gives it rarely.
- Describing changes as behaviour did not shrink the problem.

## Limits of these tests
- I wrote the rule, WHEN and THEN lists by hand. So this tests the base idea, not a machine inventing them.
- Generous: the changed files were given.
- Fuzzing is simple: 300 inputs, no objects built by the library itself, no async, classes skipped, TypeScript skipped.
- Not run against the repo's failing test. Nothing here is proven.

## Untested, my best next guess (PROPOSAL)
Idea 3 (regrow a repo test by test): its wishes come from real tests, so "which side is right" is answered.
Cheap first check: do the steps it makes look like real commits in size? Idea 5 is the other cheap one.

## Files
laws.mjs, runA.py, score.py, out/ (one file per bug), A_repaired.json, B_examples.json, PASS_LINES.md, IDEAS.md.
Run: python -I runA.py 500 ; python -I score.py
Untrusted repo code ran under Node permission mode (writes only in its work folder, no child processes), network
calls blocked inside the script (weaker than a real firewall), npm installs with scripts turned off.
