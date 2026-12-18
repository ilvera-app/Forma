# GROW1 report (2026-12-09). Plain words. Pass lines were written first: PASS_LINES.md.
Question: can the executable model (interpreter + known parts) grow itself from verified evidence, so the understood share rises round by round with no new human code?
Short answer: it grows, a little, and it stops fast. The honest result is FAIL on the main pass line. Growth by audit: +1.4 points coverage (needs +5). Growth without audit: +5.8 points, but 5 of 26 promoted entries are wrong.

## What was built (all in fork_az/guided/grow1/)
- interp3.js: DERIVE1 level-3 interpreter + a MODEL given at start (extra globals, extra node modules, unlocked property names, step budget, unlocked rules) + gap tags. Every UNKNOWN now records WHAT is missing (id:NAME, mod:NAME, deny:PROP, steps, rule:instanceof, private, iter...). Runs only under node --permission. Found while tagging: 228 of the "unknown branch" stops were one silent rule (instanceof on interpreted constructors), not 266 different things.
- grow.py: gap miner + learners + growth loop. Per gap, a FIXED MENU of candidates (written before round 1, never changed): real host global by name; real host node module by name (path also as posix/win32); unlock one denied property; step budget x4 / x16; unlock the instanceof rule. The learner picks which gap (top 3 by blocked TRAIN functions) and accepts a candidate only if the newly understood positions match the stored real outputs >= 99% on the FIT half and on the AUDIT half of the 480 inputs, >= 2 train functions newly understood, no earlier understood position changed.
- Folds = PRED1 folds (whole library groups out). Evidence = train side only (code + stored outputs). Held-out no-twin 5,182 functions used only to score. 8 rounds, 3 gaps per round.
- Files: gl.py, grow.py, analysis.py, post.py, wrong.py, leak.py, dsl.py; out/ (log_*.json per arm, analysis.txt, post.txt, wrong_entries.json, rejections.json, dsl.json).

## Pass lines and verdicts
| line | result | verdict |
|---|---|---|
| P1 coverage on held-out no-twin +5.0 over 6 rounds, no new human code | MAIN +1.37 [0.84, 1.87] (92.26 -> 93.63). Loose audit (>=90%) +2.57 [1.78,3.23]. No audit +5.83 [3.37,9.62] | FAIL for the audited system. Only the no-audit control reaches +5, and it fails P2 |
| P2 wrong promotions <= 1% after audit | MAIN: 2 of 9 distinct entries wrong when checked on ALL functions (deny:constructor 93.9%, mod:url 91.2%; each passed the audit in 1 fold where the train sample was lucky). 2 of 33 fold-entries = 6%. Wrong newly understood held-out positions 5.8% (1,860 of 31,992) | FAIL |
| P3 curve bends upward | Saturating wins vs rounds and vs promoted entries (main AIC sat -32.5, log -28.5, exp -17.6; exp minus log +10.3 [8.1,12.5], so exp is worse than log). Exponential only wins when x is cumulative evidence, but that x also flattens, so I do not count it | FAIL: concave, flat after round 3 |
| P4 end-to-end exact on ALL functions >= +1.0 on no-twin, AUC >= 0.9, ECE <= 0.02 | no-twin exact 92.32 -> 93.44 (+1.12 [0.62,1.57] at round 6); ALL 94.27 -> 95.13; flag AUC 0.924, ECE 0.004 (cross-fitted) | PASS on the point value (lower bound of the interval is 0.62) |
| Leak test (scramble held-out stored outputs, regrow fold 0) | identical promoted model every round | PASS |

## Round curve (mean over 5 folds; no-twin; coverage = functions understood on >= 95% positions)
| round | MAIN cov | MAIN exact | loose cov | no-audit cov | random order cov (3 seeds) | frozen |
|---|---|---|---|---|---|---|
| 0 | 92.26 | 92.32 | 92.26 | 92.26 | 92.26 | 92.26 |
| 1 | 92.49 | 92.53 | 93.67 | 96.51 | 92.3 / 92.3 / 92.4 | 92.26 |
| 2 | 93.27 | 93.12 | 94.44 | 97.39 | 92.5 / 92.7 / 92.7 | 92.26 |
| 4 | 93.54 | 93.37 | 94.73 | 97.99 | 92.8 / 92.9 / 92.9 | 92.26 |
| 6 | 93.63 | 93.44 | 94.83 | 98.09 | 93.0 / 93.0 / 93.0 | 92.26 |
| 8 | 93.63 | 93.44 | 94.83 | 98.11 | 93.4 / 93.3 / 93.3 | 92.26 |
Ranking by blocked count beats random order early (round 2: +1.0 vs +0.2..0.5) and random order is roughly a straight line, still below main at round 8 (+1.0 vs +1.4). Frozen = flat, as it must be. Promoted entries per fold: main 6.6, loose 8.6, no-audit 23.2.

## The landscape of ignorance (gap miner, round 0, 693 not-fully-understood functions)
Root cause counts: instanceof rule 244; deny .constructor 69; step cap 54; no tag 54; mod:path 42; mod:crypto 30; globalThis 25; for-of over unknown 24; Function 20; tagged templates 18; slow 15; Proxy 14; private fields 11; others small. Gaps with a generator in the menu closed 9 distinct entries (main): steps x4, globalThis, crypto, buffer, stream, util, Reflect (+ constructor and url in one fold each). Gap kinds with NO generator (need human code): for-of over unknown, tagged templates, private fields, Function, slow, the 54 untagged ones. After round 8 the biggest open held-out gap is still instanceof (243 functions), because the audit rejects it.

## Why the audit rejects the big gaps (measured, not guessed)
- rule:instanceof: unlocking it makes 244 functions understood but only 91.9% of those positions are right. Cause I found by looking: classes that extend Error or Node stream classes (interpreter sets Error.message as enumerable; unknown super classes continue silently). A hand fix of the first raised it to 97.4%, still under 99%. So the system could see the problem (audit) but could not repair it: it needs human code. Not done inside the loop.
- deny:constructor 93.9%, mod:path 88.3% (host path module differs from the recorded outputs: win32/posix variants tried, both worse or equal), mod:url 91.2%, mod:zlib 66.7%.
- Surprise: the unaudited, partly-wrong understanding still raises exact match a lot: no-audit exact no-twin 97.3% vs main 93.4% (lookup is right only ~5% where the interpreter does not understand, so a 90%-right interpreter beats it). Audit at 99% costs about 4 points of exact match on the held-out set. A better rule than "99% or nothing" is a provisional tier (loose arm: +1.0 exact over main, 12.4% of its newly understood positions wrong, and these must be flagged with their measured reliability). I did not test a per-gap reliability gate in the mixture beyond the calibration number below.

## Controls
- Random gap order: slower and lower (above). No audit: more coverage, 5 wrong entries of 26 distinct (instanceof 91.9, path 88.3, constructor 93.9, url 91.2, zlib 66.7), 7.95% of newly understood positions wrong. Frozen: flat. 
- Pure learned predictor on the same gaps: the 71 held-out no-twin functions newly understood by MAIN growth: grown interpreter exact 94.5% vs lookup (F6) 7.7%.
- Mixture (grown interpreter where understood, F6 lookup elsewhere): ALL 95.13%, no-twin 93.44%. Calibration of the understood flag, cross-fitted: AUC 0.924 (round 0: 0.935), ECE 0.0040.

## Oracle-assisted vs oracle-free
- All 9 grown entries for globals and modules are oracle-assisted: the model calls the real host module or global inside the sandbox (as the seed table already did for Math, JSON, String...). 0 are oracle-free. Entries for step budget, unlocked property, unlocked rule call nothing extra.
- Oracle-free probe (dsl.py): black-box search of a small string DSL (depth <= 3, 29 atoms) for 5 real path functions. Exact match on fit, held-out and 16 edge cases: 1 of 5 (isAbsolute), and I wrote an atom that is nearly that function ("drive"), so even that is aided. basename 98.1% on fit but not exact; extname 99.4% fit, not exact; dirname, normalize: nothing. So oracle-free learning of module behaviour is not shown.
- Helper functions from other units (learner b): zero blocked functions in this data (no unknown identifier is a sibling helper; all require() targets are Node core modules). Nothing to learn, not tested.
- Laws (learner c): NOT done in this run. exp1 laws exist but were not wired into the interpreter; no claim.

## Honest accounting of aid
- Hand-written: the tree-walker (60 AST node handlers), the builtin table (~58 named builtins), the fixed 5-generator menu, the gap tags, the acceptance test. Rounds added ZERO new human code (aid index of promoted entries: 0 of 33). But every grown entry came out of my menu: the learner chooses and verifies, it does not invent a new kind of fix. Two optional human fixes (errmsg, superabort) exist in interp3.js behind flags, unused in all arms; errmsg tested only as a post-mortem.
- Share of model behaviours that is hand-written: round 0: 100%; round 6 (main): about 118 seed vs 6.6 grown per fold = 95%. Grown share is small and mostly oracle-assisted.

## What this says (plain)
1. A self-growth loop works mechanically: it finds the gaps, picks fixes by evidence, rejects a bad fix with a reason (leak test passes, random order and frozen behave as they should).
2. It does not bend upward. The gaps that can be closed from a menu are few and big-first, so the curve is concave and flat after round 3. Real next step is not more rounds, it is new KINDS of fixes (repair the interpreter faults the audit exposed, for-of over unknown, private fields), and those need human code for now.
3. The strict 99% audit protects fidelity but is expensive: it leaves about 4 points of exact match on the table. A provisional tier with a measured reliability might pay off; untested here.
4. The audit is not a guarantee: two entries passed in one fold on a lucky train sample but are 91-94% right overall (P2 FAIL). Needs a bigger or stratified audit sample.
Caveats: per-function results are from one run each (random arms 3 seeds); intervals are over library groups (bootstrap). Host is Windows Node 24; the stored outputs may come from another platform, which can explain the path result.
