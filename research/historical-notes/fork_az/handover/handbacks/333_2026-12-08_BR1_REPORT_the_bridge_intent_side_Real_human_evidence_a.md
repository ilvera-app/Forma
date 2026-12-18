time: 2026-12-08T17:55:55.792Z
source: agent-ac8a43f6e511db530.jsonl
(helper output, saved verbatim; not owner text)

# BR1 REPORT: the bridge, intent side. Real human evidence as the judge (2026-12-08)
(Write refused to create fork_az/guided/br1/REPORT.md, so this is the full report. Pass lines: fork_az/guided/br1/PASS_LINES.md, written first. Raw tables are in br1/exp_ana_out.txt, exp_ana3_out.txt, exp_ana2_out.txt, ana_core_out.txt, ana_curve_out.txt, harvest_stats.txt. Hand-check files: br1/reports_sample_RALL.md and reports_sample_SQ0.md. I appended one line to fork_az/MASTER.md. Every number is from my scripts and can be wrong. One seed (0). Intervals are 95% bootstrap over libraries.)

## One-line verdict
Real human tests exist for about 1 in 5 real functions. They are true: the stored original passes 96% of them. They carry real intent: handed over as examples, they are worth about as much as 20 simulated answers. But as a replacement for the simulated person in the question loop they FAIL (4% vs 22% success). They are also not a safe judge on their own, because wrong look-alikes pass them.

## 1. Harvest: how many real functions have human-written intent (H1)
Method: 454 repos parsed as text with the TypeScript parser, 0 parse crashes. Expected values come from my safe literal evaluator, and no repo code was run in this step. I found 70,755 calls to the libraries' own API in test files. The store has 643 functions in the 106 libraries that have a clone.

| evidence for a stored function | functions | share |
|---|---|---|
| at least 1 test call at all | 217 | 33.7% |
| at least 1 exact one-argument assertion (literal input -> expected output) | 119 | 18.5% |
| at least 3 exact | 49 | 7.6% |
| at least 10 exact | 22 | 3.4% |
| anything checkable (exact, throws, README example) | 147 | 22.9% |
| "must throw" test | 35 | 5.4% |
| README example with an answer | 41 | 6.4% |
| JSDoc @example | 21 | 3.3% |
| types known (d.ts or typed) | 99 | 15.4% |
| doc sentence | 126 | 19.6% |
| only a doc sentence, nothing checkable | 62 | 9.6% |
| NOTHING at all (no test, example, type or sentence) | 350 | 54.4% |

- **Repo-wide:** 2,832 API functions are called in tests. Of those, 725 (25.6%) have at least 1 exact assertion, 436 (15.4%) at least 3, and 207 (7.3%) at least 10. The rest are only "call" or "truthy".
- **Items by kind:** exact 16.3%, throws 2.2%, weak (truthy, falsy, not-equal) 8.4%, call-only with no checkable answer 73.0%.
- **One-argument exact items:** 4,206 (text 2,708, arrays 518, objects 540, numbers/bool/null 440). 2,185 items came from table-driven loops.
- **Coverage outside the clones:** 45 of the 150 T1 libraries have a clone, and 0 of T2. Outside those 106 libraries the store has no test files at all.
- **Hand check R1 (20 random items, I read the test line):** all 20 are real assertions and my reading is right. 15 have a literal input I can run. 5 do not (variable or NaN input). PASS.
- **Extraction check H2:** of 1,660 checkable items, the stored original reproduces 1,599 = 96.3%. By kind: tests 97%, throws 96%, README 87%, truthy 100%. 130 of 149 targets reproduce fully. PASS (line 90%). Misses (version drift or my extractor) are dropped from the loop.
- **Units run only through the sandbox:** the runner is node --permission, no writes, no child processes, cleared environment. It ran all 12,395 pieces on 1,397 test inputs.

## 2. Real-human loop vs simulated human (L1, L2)
**Setup**
- **Targets:** 132 stored functions with at least 1 exact item, from 52 libraries. 62 of them are color-convert (warning). Strict removal: same package, same first name part, and source-token copies above 0.5.
- **Ceiling:** a judge-correct piece exists in memory for only 44 targets = 33.3%. "Judge-correct" is the grow1 rule: at least 99% agreement with the original on 1,232 unseen inputs and at least 95% on informative ones.
- **Engine:** my own compact version of the SYS2 steps (name prior, best-split question, battery and evidence inputs, penalty per broken answer). It is NOT the SYS2 code. Do not compare absolute numbers with SYS2's 29.4%.
- **Wish:** name words.
- **SIM person:** answers the target's exact output.
- **REAL person:** answers only from the target's own tests and README, and says "I do not know" otherwise.

| arm | what the person gives | success % [95%] | among the 44 with a correct piece | answers given |
|---|---|---|---|---|
| NAME | words only | 2.3 [0.0,8.6] | 6.8 | 0 |
| SIM Q | 10 questions, exact answers | 22.0 [10.6,49.4] | 65.9 | 10 |
| SIM Q, 10% wrong and 10% unknown | same | 19.7 [8.8,45.2] | 59.1 | 8.9 |
| SIM 20 examples | 20 random inputs | 17.4 [7.8,41.3] | 52.3 | 20 |
| SIM 3 examples + 10 Q (10% noise) | | 20.5 [10.1,47.0] | 61.4 | 12 |
| REAL-QA | questions, answered only if the evidence covers the input | 3.8 [0.5,12.1] | 11.4 | 0.2 of 40 asks |
| REAL-QA, evidence inputs only | same | 4.5 [1.1,12.7] | 13.6 | 0.3 of 40 |
| REAL 3 examples | 3 of their tests | 12.1 [6.3,26.2] | 36.4 | 1.9 |
| REAL 3 examples + Q | | 12.9 [5.6,31.0] | 38.6 | 2.1 |
| REAL all evidence | every test or README item | 15.2 [6.6,36.4] | 45.5 | 10.6 |
| shuffled evidence (control) | another function's tests | 0.0 | 0.0 | 10.6 |

- **Without color-convert (70 targets, 60% have a correct piece):** NAME 4.3, SIM Q 38.6 [26.5,50.7], SIM 20 examples 31.4, REAL-QA 7.1, REAL 3 examples + Q 22.9, REAL all 27.1 [16.9,37.8], shuffled 0.0.
- **Paired differences (points):**
  - REAL-QA minus SIM Q: -18.2 [-41.8,-8.9].
  - REAL all minus SIM 20 examples: -2.3 [-11.1,+2.4], no difference.
  - REAL 3 examples minus SIM 3 examples: +3.0 [-2.8,+9.4].
  - REAL all minus shuffled: +15.2 [+6.6,+36.4].
- **Why REAL-QA fails:** the system asks about inputs it picks, and a test file covers only a handful of inputs. The person answers 0.2 of 40 questions. Asking 120 times gives 5.3% (+0.8 [0.0,+3.6]). When the person hands over the tests as examples, they work as well as 20 simulated answers.

**Gated delivery** (deliver only if no given answer is broken and at least g answers were given; shares of ALL targets):

| arm | g | right | wrong commit | "I do not know" |
|---|---|---|---|---|
| SIM Q | 1 | 20.5 | 16.7 | 62.9 |
| SIM Q, 10% noise | 1 | 12.1 | 7.6 | 80.3 |
| REAL all | 1 / 3 / 5 / 8 | 12.9 / 6.8 / 5.3 / 3.8 | 25.0 / 13.6 / 6.1 / 4.5 | 62 / 80 / 89 / 92 |
| REAL 3 examples + Q | 1 / 3 | 12.9 / 7.6 | 28.8 / 16.7 | 58 / 76 |
| REAL-QA | 1 | 2.3 | 3.0 | 94.7 |
| shuffled | 1 | 0.0 | 53.8 | 46 |

- No arm reaches "wrong at most 5% with useful success" on these targets.
- Real and simulated give a similar right-to-wrong trade-off. REAL all at g=5 gives 5.3 right and 6.1 wrong. SIM Q with 10% noise gives 12.1 right and 7.6 wrong. A difference is not proven.
- **Leak test (name words deleted AND strict copy removal 0.3):**
  - REAL all: -3.8 [-14.5,+0.4]. REAL 3 examples + Q: -2.3. SIM Q: -0.8. SIM 3 examples + Q: -6.1 [-17.7,-2.0].
  - Name deleted only: REAL all -1.5, SIM Q -3.0, REAL 3 examples + Q -3.0.
  - Shuffled evidence gives 0.0% success.
  - The pre-registered combined test misses by 0.8 for REAL all.
- **NOT run:** the doc-sentence wish arms (the machine was overloaded) and extra seeds.

## 3. Identifiability: do the tests alone pin the function? (I1)
- **Result:** 55 targets have at least 3 exact items. A judge-correct piece exists in memory for 29 of them. The set of pieces that pass ALL the tests contains a judge-correct piece for 20 of 55 = 36% [24,49]. Line 50%: FAIL.
- **Among the 29 where a correct piece exists:** it is inside the pass-all set for 20 (69%). The pass-all set is empty for 25 of 55, because real tests are stricter than any piece in memory (arrays, numbers, odd inputs).
- **More evidence** (items drawn at random; pick = best name match among pieces that pass all drawn items; success %):

| items given | 0 | 1 | 2 | 3 | 5 | 10 | 20 | all |
|---|---|---|---|---|---|---|---|---|
| success | 3.0 | 10.8 | 19.8 | 20.3 | 21.3 | 19.5 | 19.3 | 14.4 |

  Three items are enough and more adds nothing. "All" is lower because the strict set empties.
- **Which evidence carries information** (share of single items that alone separate a look-alike from every correct piece):
  - exact answers 30.3% (439 items), "must throw" 41.7% (12), truthy 60% (10)
  - non-text input 39.7% (68), special characters 34.7% (170), empty text 33% (9), only spaces 30% (10)
  - plain happy-path text 25.5% (204)
- **Reading:** edge items separate about 1.4 times more often than happy-path ones. They also wrongly fail correct pieces more (non-text input: 48% of correct pieces fail it, plain text: 11%), because the judge has text inputs only. Head to head on the same 9 targets, 3 edge items give 12.6% and 3 happy items give 12.2%. No difference shown (n too small).

## 4. Value signal: do tests decide near-twins? (V1)
- **Tied on all old probes (631 pool plus 1,172 battery) but mixed correct and wrong:** only 9 targets (line 20). FAIL.
- **Near-tied (at least 97% on both):** 25 targets. Tests split the set in 16 of 25, but match the judge exactly in only 3.
- **Among near-tied pieces:** P(correct | passes all repo tests) = 0.59 (66 of 111). P(correct | fails some) = 0.10 (76 of 788). The gap is +49 points (line 20 met). Precision 59% against a line of 70%: FAIL.
- **Across pieces:** Spearman between test-pass share and wide agreement has mean 0.32, with 90% of 31 targets above 0. So tests are a real but weak value signal.
- **Tests as the last gate on the SIMULATED system's deliveries (132 targets):**

| rule | right | wrong | "I do not know" |
|---|---|---|---|
| always deliver (SIM Q) | 22.0 | 78.0 | 0 |
| own gate (no answer broken) | 20.5 | 16.7 | 62.9 |
| passes ALL repo tests | 13.6 | 12.1 | 74.2 |
| both | 13.6 | 7.6 | 78.8 |
| SIM Q 10% noise, both | 8.3 | 3.8 | 87.9 |
| SIM 20 examples, both | 12.1 | 5.3 | 82.6 |

  Tests catch 84% of wrong SIM Q deliveries (87 of 103). They also reject 38% of correct ones (11 of 29), because they judge more strictly than the text-only judge. Honest reading: repo tests are the best breaker for look-alikes we have, and they cost recall.

## 5. Intent report in plain words (20 hand-checked)
- **Format** (br1/report_gen.py):
  - the wish and the delivered piece
  - what the evidence says: 3 examples and must-throw cases
  - passes k of n, and which cases fail
  - what NO evidence covers: empty text, spaces, special characters, long input, non-text input, errors
  - doc sentence, types, and a verdict
- **Hand check of 20** (reports_sample_RALL.md): every statement is true by construction.
- **Overconfident reports:** 5 of 20 say "passes everything" while the judge says WRONG.
  - isPalindrome passes 11/11 isAlphanumerical cases.
  - isRank passes 6/6 isAlphabetical cases.
  - has-glob passes 101/101 is-glob cases.
  - Two more rest on thin evidence (1 and 3 cases).
- **Fix and its limit:** I changed the verdict text to say "evidence is thin, a look-alike could pass" when there are fewer than 5 cases or no edge cases. The 101-case is-glob report still says "edge cases covered" and is wrong. I could not remove that limit.

## Pass lines
| line | result |
|---|---|
| H2 extraction at least 90% | PASS 96.3% |
| R1 hand check at least 80% real | PASS 20/20 (15 usable) |
| L1 REAL-QA at least 0.5 x SIM | FAIL 3.8 vs 22.0 (ratio 0.17) |
| L2 leak change at most 3, shuffled at most 2% | shuffled PASS 0.0%; leak FAIL by 0.8 on REAL all (-3.8, interval touches 0) |
| I1 at least 50% contain a correct piece | FAIL 36% |
| V1 at least 20 targets, precision at least 70%, gap at least 20 | FAIL (9 strict and 25 near targets; precision 59%) |

## Honest limits
- Single seed.
- The wish is name words only.
- The judge sees text inputs only.
- 47% of targets are one library (color-convert), where almost no correct piece is in memory.
- The stored package version may differ from the repo checkout (about 4% of items).
- Table-driven tests are only partly parsed.
- Multi-argument calls (about half of exact items) cannot be used by one-argument units.
- A real person was never tested.
- The engine is mine, not SYS2.

## Files (all under C:\Users\ilver\Desktop\AI\fork_az\guided\br1\)
- **Code:** harvest.js, link.py, prep_targets.py, run_ev.py with runner_ev.js, common.py, engine.py, exp.py, exp_ana.py, exp_ana2.py, exp_ana3.py, ana_core.py, ana_curve.py, report_gen.py.
- **Data:** evidence.json, targets.json, judge.npz, exp_results.jsonl (rows with seed 1 are partial and ignored), ev_res_*.jsonl.
- No process of mine is left running.
- I did not touch e2e, pv4, night*, system, system2, g2, prove2, or the Lean kernel.
- A permission request to raise process priority was denied, so I left it alone.
- A milestone line was appended to fork_az/MASTER.md.

