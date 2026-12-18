# PROJ3 pass lines (written 2026-12-10 15:35, BEFORE running anything)

Base: PROJ2 store (312 done packages, read.json.gz outputs on 2,486 inputs per function) read from proj2/out (not changed).
Code copied from proj2 into proj3 (proj2/ files are not changed).

## Part 1 PRECISION (behaviour reports only)
Changes, decided now from the PROJ2 40-sample false-alarm kinds (those kinds were seen; the new sample is not):
- D5 (cross-package disagreement) and D6 (duplicate helper) become NOTES. They are not counted as issues.
- D4 (twice changes result) only on "content-keeping" functions: on ASCII inputs with letters, the output keeps the input's letters (same casefolded multiset) on >= 90% of them. (Removes extractors like ext(), where twice makes no sense.)
- D9 final sigma uses the Unicode Final_Sigma rule: a CASED letter before it (case-ignorable marks skipped) and no cased letter after. (Removes sigma after CJK.)
- D8 (throws on '') only on text-like functions (same text-like rule as D7/D9). (Removes number formatters given a string.)
- D1, D2, D3, D7 unchanged.
| id | line | pass if |
|---|---|---|
| P1 | new random sample of 60 behaviour reports, seed 3003 (fixed now), drawn from ALL behaviour reports of all packages with the new rules (sorted by pkg, det, fn), hand-labelled bug / style / false alarm | bug >= 60% (>= 36 of 60) |
| P2 | every report in the sample is shown by the real code (PROJ2 fresh-process re-run result kept) | 100% |
Label rule (fixed now): bug = a normal user of a function with this name would call the output wrong; style = a design choice or debatable; false alarm = the check itself is wrong. Examples kept in out/sample60.json with labels.

## Part 2 NO-REGRESSION GUARD (every wish run)
After an edit, for every behaviour check D1, D2, D3, D4, D7, D8, D9 (new rules), the package's hit count must not rise, and the wish's own target must not rise.
If it rises: first roll back the edited functions one at a time (those that add hits); if it still rises, block the whole run (package keeps old code).
| id | line | pass if |
|---|---|---|
| G1 | the 219 PROJ2 wish runs (same pkg, wish pairs) re-run with the guard; blocked runs and rolled-back functions listed | reported |
| G2 | accepted final edits with any guard rise | 0 |

## Part 3 WISH BY SEARCH (rule first, then search on the leftover functions)
Spec per remaining function: allowed set A (below). Outside A: new output == old output exactly. Inside A: the wish's check has 0 hits for this function. Plus the guard.
- W1 Unicode letters (D3): A = inputs that are not pure ASCII.
- W2 whole characters (D7): A = inputs with an astral character (surrogate pair). Inside A also: when defined, output == the code-point oracle (old function run on the input with each astral char replaced by a unique private-use BMP char, then mapped back).
- W3 NFKC (D4 on NFKC inputs): A = inputs where NFKC(x) != x.
- W4 ss / final sigma (D9): A = inputs with sharp s, a letter from the titlecase table, or a Greek sigma.
- W5 empty-safe (D8): A = {''} (already reached in PROJ2; re-run with the guard only).
Search = local IR edits from a small hand-written library (whole-character view of a string variable at chosen sites, u-flag / Unicode classes on one regex, title-case or final-sigma on one case op, normalize at input / output / helper, '' guard), single edits first, then pairs, then triples; cheap staged filter first, then exact verification on stored + fresh + adversarial inputs + a NEW adversarial set made for PROJ3 (seed 3003).
| id | line | pass if |
|---|---|---|
| S1 | goal reached (wish target 0 hits in the package, new rules) with rule + search, over the same 219 runs | >= 70% |
| S2 | unintended changes (outside A) in accepted edits | 0 |
| S3 | guard regressions in accepted edits | 0 |
| S4 | rule-only vs rule + search goal-reached rates on the same runs, same rules | reported |
| S5 | one planted fault per wish (a deliberately wrong candidate that changes behaviour outside A, shown to change outputs) is rejected | 5 of 5 |
| S6 | emitted JS == edited IR on every accepted edited function | 100% |

## Part 4 FIX ONCE, APPLY EVERYWHERE
Each accepted search edit is turned into a pattern (library edit + the shape of the edited sub-expression). It is tried on every other exact function in the same package and in the whole store with the same pattern, each verified with the same spec and guard.
| id | line | pass if |
|---|---|---|
| F1 | extra functions fixed (target hits gone, spec kept) | reported (count, in-package and cross-store) |
| F2 | unintended changes in accepted propagated edits | 0 |

## Part 5 TIME
| id | line | pass if |
|---|---|---|
| T1 | edit + search + verify per package run | median < 60 s; max reported |

## Honesty
Never round a fail into a pass. Changes after seeing results are marked. Labels are my own judgment. Third-party code only under node --permission (read-only, no children, cleared env, no network). BelowNormal, at most 2 processes.
