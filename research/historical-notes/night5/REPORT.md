# N5: test-free judge and crowd pull on real bug pairs (2026-12-06)

## Short answer
- Early kill line K1 FAILED: 146 usable pairs (line 150), from 69 repos (line 30 met). Not rounded. 
- Because of that, the real tests were NOT run as tests. I wrote in PASS_LINES.md "under K1: run nothing else". I then ran the analysis anyway, as EXPLORATORY only (no verdict, nothing here counts as pass or fail of the judge). Reason: it is cheap and the owner will want to see the numbers.
- Crowd pull: K2 FAILED too (43 pairs with a twin; line 100). "Not tested."
- Exploratory result: no behaviour signal beats "fixed = longer". Nothing found. No breakthrough.

## Data (counts)
- 2,970 pairs -> 1,012 verified both sides (N4) from 186 repos (of 263 repos total).
- I ran both extracted versions on the 1,262 fixed probe calls (sandboxed: node --permission, no write, no child process, cleared env, network blocked; Idle priority; 1 process).
- First run: 213 pairs failed to load because I ran the stored text of TypeScript units (types not stripped). That was my loader mistake; I re-ran them through closure.js (which strips types). First run gave 129 usable, after the fix 146. K1 failed in both cases.
- Usable = both versions >= 10 non-throwing calls and >= 3 different outputs, and the two versions differ on >= 1 probe.
  - not informative: 574 (functions mostly throw on the generic probes)
  - identical on all probes: 292 (the bug is not visible on these probes)
  - usable: 146 pairs, 69 repos. Biggest repos have 5-7 pairs each (negotiator 7, bytes 7, camelcase 7, regenerate 6...). Clustering is mild.
- Split by repo (md5 mod 3): train 88 pairs, test 58 pairs / 27 repos. Test pairs are small, so all error bars are wide.

## Baseline recomputed
"Fixed version is longer": 81.7% on 142 answered pairs (4 equal length), CI over repos [74, 89]. Test repos: 82.1% (CI 71-91). Same as N3-D (82% on 57). This is a strong dumb baseline.

## Exploratory judge numbers (accuracy on answered pairs; test repos; coverage = share answered)
| signal (one rule) | test acc | answered | CI 95% over repos |
|---|---|---|---|
| longer = fix (baseline) | 82% | 56/58 | 71-91 |
| throws less = fix | 54% | 24 | 33-74 |
| fewer undefined/NaN = fix | 0% (1 pair); train 82% on 17 | 1 | meaningless |
| more idempotent = fix | 62% | 13 | 33-88 |
| more distinct outputs = fix | 50% | 30 | 30-70 |
| agrees with pool (output frequency in 7,979 pool functions) | 64% (train 51%) | 42 | 50-81 |
| returns-input less = fix | 44% | 18 | 18-67 |
| Model M (all behaviour signals, no length), train-fit | 42% | 48/58 | 27-57 |
| Model M + length | 75% | 56 | 60-87; vs baseline diff CI -14 to -2 points (worse) |
Pass lines J1 (M >= 65%, lower bound > 55%), J2 (beats baseline) FAIL. J3 (M+L beats baseline) FAIL. J4 (shuffled control): real M 42% is below the control 97.5th percentile (67%), FAIL. (Reported only because the exploratory run was done; K1 had already ended the test.)
- Many signals on very few pairs: one train number (undef 82% on 17) did not hold on test (1 pair). Treat as noise.
- J5 hand check: I read 6 pairs where the fix is SHORTER (not the required 20 where M and B0 disagree; M is useless, so I stopped). 2 of the 6 are not bug fixes of this function but a rewrite/simplification (cosmiconfig drops a guard; dotenv parseFast rewritten); http-errors fix makes the function THROW more (29% vs 0%), which is the opposite of the "throws less" rule. So the "fix" label itself is noisy.

## Crowd pull (exploratory; K2 failed so "not tested")
- Twin rule as in PASS_LINES (chosen only from calls where parent and fix agree; sim >= 0.9; other package family; not a text copy). Pool = night2/a fp.jsonl, 7,979 distinct functions, 2,121 packages. Hash compatibility check: 71% of pair outputs appear in the pool's output table (so the hashes match).
- Pairs with any twin: 43 of 146 (30 repos). All 43 have a differing call a twin can vote on.
- Fix moves toward the twin consensus in 16, away in 17, tie 10. Share toward 48% (CI over repos 29-69). Random-pool control: 42% (2.5-97.5 pct 32-49). Not above the control. No pull seen. With 33 answered pairs this can only exclude a large effect.

## What this says
- The wall is the same as N3-D: only ~14% of verified pairs (146 of 1,012) show a behaviour change visible on generic probes in a function that does not mostly throw. Most real bugs are about specific inputs the generic probes never touch.
- On what we could measure, behaviour alone does not tell fix from parent better than text length, and the fix does not move toward its twins. This is not a clean negative: 58 test pairs, 43 twin pairs, wide error bars. It is also not a positive.
- Next honest step, if wanted: use the failing TEST's inputs as extra probes (they exist for the 1,778 bug rows) instead of generic probes. That is a build, not run here.

## Safety and files
All third-party code ran only under node --permission (no write, no child process), cleared env, network blocked. No downloads. Disk C ~110 GB free. My processes stopped. Nothing outside night5/ changed (read only: night2/a, night3/d, night4). e2e/, pv4/, Lean kernel untouched.
Files in night5/: PASS_LINES.md, harness5.js, run5.py, rerun5.py, feat.py (counts), expl.py (twins, crowd), judge.py (signals, model, control), probe_out2.jsonl (per-call outputs), feats.pkl, expl.pkl, expl.log.
