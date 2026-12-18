time: 2026-12-07T20:02:50.095Z
source: agent-ad1dc879ad621acc8.jsonl
(helper output, saved verbatim; not owner text)

TR-C finished. The report is at C:\Users\ilver\Desktop\AI\fork_az\guided\tr\c\REPORT.md. The pair file for CTX1 is C:\Users\ilver\Desktop\AI\fork_az\guided\tr\c\pairs_verified.jsonl.

**Verdict:** the data test passes and the prediction test fails. Real human refactor/perf/cleanup edits show no single clear taste axis.

**What I did**
- I mined all 454 local git histories (bd2 and bd3) and found 4,659 candidate before/after function pairs. No download was needed.
- 2,860 pairs had no `this`/`super` and went through the breaker: night4 closure extractor, then pd harness5 on night4 inputs plus the pd edge battery (2,216 calls). It ran under node --permission with a cleared environment, network blocked, Idle priority and two processes.
- Preserving means equal on all 2,216 calls and informative (>=10 non-throwing calls, >=3 distinct outputs). Of the 2,860 pairs, 806 failed to extract, 246 did not run, 378 differed on some call, 976 agreed but were uninformative, and 454 were preserving.
- PASS_LINES.md was written before any result and was not changed.

**Results against the pass lines**

| Line | Needed | Got | Result |
|---|---|---|---|
| D1 data | >=300 pairs, >=50 repos | 454 pairs, 147 repos (a stricter subset gives 308 pairs, 135 repos) | PASS |
| D2 purity (30 hand-checked) | >=24 | 26 are real same-job tidy or speed edits; 4 are type-only edits | PASS |
| C: "shorter" dominant | >=65% | 58.3% of 367 pairs where length differs, interval [48, 67] | not dominant |
| M1: model lower bound above 50% | >50% | best model 58.9% [52.8, 64.3] | pass |
| M2: model beats best baseline by 5 points | +5 | "fewer tokens" 56.7%, model 58.9%, so +2.2 | FAIL |
| M3: shuffled-label control | 45-55% | 55.0% [50.2, 59.6] | FAIL (borderline) |

The prediction test (M) fails overall. On the stricter subset (semicolon-only edits dropped, at most 5 pairs per repo, 308 pairs), the model scores 58.1% against 57.1% for "fewer tokens", about +1 point. The control there is 51.9%.

**Axes that move from before to after**
- The share is out of the pairs where that axis moved at all.
- Fewer regex literals: 79% of 24 pairs.
- Fewer built-in calls: 65% of 113.
- Fewer total calls: 62% of 143.
- Fewer let/var (more const): 61%.
- Lower loop-step proxy: 61% of 49.
- Fewer branches: 58%.
- Longer identifiers: 62% of 362.
- Duplicated text goes up in 59% of 150 pairs.
- Robustness and idempotence are equal by construction, so they cannot be an axis here.
- Most single axes sit at 50-65% with intervals touching 50%.

**Caveats**
- "Same behaviour" means equal on 2,216 probes, not a proof.
- A few perf pairs could differ on inputs I did not test (cookie validation skipped for the default encoder, big-integer trim).
- fork_az/guided/eff was not used, so efficiency is only a static proxy (loops, nesting, regex). There is no real step counter.
- Part 1: I fetched three pages this session (CodeReviewer abstract, Wikipedia on cyclomatic complexity, RefactoringMiner README). The rest of the survey is from memory and the report labels it that way.

**3 best next ideas**
1. Split pairs by commit kind (perf, refactor, style) and use real step counts for perf pairs. The mixed pool may hide a clean "steps go down" axis.
2. Learn from ESLint `--fix` before/after pairs. They are exact, free, and easy to hold out by repo.
3. Pair review comments with the edits they caused, and test whether the edit class is predictable from the comment text.

**Drop this line if** perf-only pairs with real step counts, and lint-fix pairs, also stay at 55-60% on every axis.

Scratch (units, todo files, cwd) is deleted and my processes have ended. I touched nothing in e2e/, pv4/, night*/, the Lean kernel or Ilvera OS.
