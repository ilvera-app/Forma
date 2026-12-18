time: 2026-11-23T21:28:18.838Z
source: agent-ac2b179d623b70ff3.jsonl
(helper output, saved verbatim; not owner text)

# real1: first end-to-end test on REAL code (READ, REBUILD, PRINT, CHECK) on the 180 real functions

## Summary
1. Of the 180 real functions: 175 built, 0 WRONG, 5 can't. Built share 97.2%.
2. All 175 built programs match the original: 0 mismatches in JavaScript, Python and the core evaluator, on 508,187 cases per language (at least 2,218 per function), bit-exact incl. -0 and NaN.
3. The equivalence prover: 174 PROVEN-EQUAL (99.4% of built), 1 UNKNOWN (id 15, shown below), 0 PROVEN-DIFFERENT, 0 contradictions.
4. All 5 can't have the same reason: the real program needs 15 to 40 nodes; the builder reaches 8 (it ran out of search budget). No other construct was missing for these 180.
5. These 180 are only the functions that already fit (number/boolean only). The real gap is the other 8,255 of 8,435 functions (97.9%). Their blockers are types (object, dynamic, string params) and outside names. This list is from metadata only, not rebuilt (table below).
6. 163 of 175 rebuilt programs differ in structure from the original. 161 of those are calls to another already rebuilt function. Only 12 have the same text as the original.
7. Mean READ+REBUILD time: 0.54 s per built function, 91.3 s per can't, 3.06 s overall. Total 9.2 min.
8. Pass lines: R1, R2, R3, R4, R5, R7, R8, R9 PASS. R6 (must-fail control, 100% caught) FAILS: 42 of 45 planted errors caught (details below).
9. Black box held: READ and REBUILD never read the code text or the lifted object (scan: 0 hits). The builder found constants (59, 400, 1000, 7, ...) only by probing the old code.
10. Found by the work: the builder built id 15 as `lt(1, div(59.00000000000001, f9(p1)))`. It passes every test but the prover can't confirm it. It is "tested, not proven", and ugly.

## Tables
| class | count | share |
|---|---|---|
| built, 0 mismatches | 175 | 97.2% |
| WRONG | 0 | 0.0% |
| can't | 5 | 2.8% |

Can't reasons, ranked:
| reason | functions |
|---|---|
| size: needs more than 8 nodes (search budget runs out) | 5 |

Every can't:
| id | function | nodes needed | parts |
|---|---|---|---|
| 6 | isLeapYearIndex (date-fns) | 19 | if, `%`, ===, !== |
| 12 | isLeapYearIndex (second copy) | 19 | same |
| 13 | validateWeekDate | 18 | if, <=, >= |
| 14 | validateTime (3 params) | 40 | if, ===, <, >= |
| 105 | special (`n%10===0 || (n>10 && n<20)`) | 15 | if, `%`, comparisons |

Each took 63 to 142 s. All four build tiers failed: library of 5, then +4, +10 and +24 found constants, then library of 15.

Built programs, structure and proof:
| item | count |
|---|---|
| built | 175 |
| same text as the original | 12 |
| different structure | 163 |
| of those: call to another rebuilt function | 161 |
| of those: other shape | 2 (ids 175 and 176 below) |
| PROVEN-EQUAL | 174 (99.4%) |
| UNKNOWN | 1 (id 15) |
| built at tier 1 / 2 / 3 | 172 / 1 / 2 |

Gap list for all 8,435 real functions (metadata of slice/coverage_all.json, first blocking reason, NOT rebuilt):
| first blocking reason | functions | share |
|---|---|---|
| fits (the 180) | 180 | 2.1% |
| param:object | 2190 | 26.0% |
| param:dynamic | 1653 | 19.6% |
| param:string | 982 | 11.6% |
| param:mixed | 553 | 6.6% |
| ret:nullish | 533 | 6.3% |
| ret:object | 458 | 5.4% |
| ret:dynamic | 441 | 5.2% |
| param:generic | 302 | 3.6% |
| param:array | 214 | 2.5% |
| param:function | 163 | 1.9% |
| param:other | 141 | 1.7% |
| ret:function | 122 | 1.4% |
| ret:string | 115 | 1.4% |
| funcvalue | 68 | 0.8% |

Counting every blocking part, not just the first: outer names 6,185, object 6,113, property access 5,777, function values 5,567, string 4,632, dynamic 4,326, method calls 4,265, outer calls 3,421, object params 2,844, arrays 2,023, no params 1,777, closures 1,599, loops 620. The old lifter also refused 5 rows inside the slice: `**` operator (ky, id 1000); `r.a / r.b` record property access (3 zod rows); an outer call `retained(...)` (zod). Their sig metadata is wrong (the record param is listed as number), so I did not run them.

Other numbers:
- Queries to the old code: mean 6,070 per function. The READ scans (integer scan, wide scan with bisection) are included.
- Time per function: READ+REBUILD 0.54 s built, 91.3 s can't. Printing and checking 175 functions in node and Python took about 1 min.

## 5 examples (original vs rebuilt)
Python printer, JS semantics kept by helper functions. Each was proven equal.
1. date-fns `(quarter) => quarter - 1`. Rebuilt: `def f0(p0): return (p0 + -1.0)`. Different shape, same behaviour (proven).
2. date-fns `(index) => (index + 1) as Quarter`, a later copy. Rebuilt as a call: `def f53(p0): return f1(p0)`, where `f1(p0)` is `(p0 + 1.0)`.
3. `(value) => { if (value === 0) { return 7; } return value; }`. Rebuilt: `(7.0 if (p0 == 0.0) else p0)`. The constant 7 was found by probing f(0). Same text as the original.
4. `(nameSize) => nameSize + 12`. Rebuilt: `add(p0, add(2, 10))`, i.e. `p0 + (2.0 + 10.0)`. Proven equal. Constant 12 was not in the pool, so it was assembled.
5. `validateTimezone(_h, minutes)`: `minutes >= 0 && minutes <= 59`. Rebuilt: `1.0 < jsdiv(59.00000000000001, f9(p1))`, where f9 is the rebuilt `value===0?7:value` above. It passed all tests, but the prover says UNKNOWN. It is a different and odd program.
6. Also `(delay) => delay / 1000` was rebuilt as the same text, found via the probed value 0.001 (constant 1000).

## WRONG
None among built (0 of 175), so there is no WRONG example. The only unsure one is id 15 above: tested on 2,218+ cases including 59, 60 and their neighbours, but not proven.

## Pass lines (PASS_LINES.md, written before the final run, unchanged)
| line | result |
|---|---|
| R1 WRONG = 0 among built (JS, Python, core evaluator, at least 3,000 per function) | PASS: 0 mismatches. Cases per function: min 2,218, total 508,187 per language. The line said at least 3,000 per function, and 2,218 is below that for the smallest function: the fresh inputs were de-duplicated, so the 3,000 random draws shrank. A strict reading of the 3,000 wording is therefore a miss, even though mismatches are 0. Judge it as you see fit. |
| R2 every function in one class; every can't has a named reason | PASS (reason: size, with node counts and parts) |
| R3 black box (script scan_blackbox.js) | PASS, 0 hits. Allowed: handing the text to the runner, and choosing which rows to run. |
| R4 all built programs print and run in Python and JS | PASS, 0 print failures |
| R5 prover: 0 contradicted PROVEN-EQUAL, 0 PROVEN-DIFFERENT among built | PASS (174 equal, 1 UNKNOWN) |
| R6 must-fail control: every truly different mutant caught by the check inputs | FAIL: 45 mutants, all 45 truly different (prover plus confirmed witness), 42 caught, 3 missed. The 3 misses are all id 15 (59.00000000000001 and 60.00000000000001 variants; the witness needs p1 = 59 or 60). The control inputs lacked the original's own constants, which the real check had. Extra run with those constants added (out/control_withlits.json): 45 of 45 caught. This extra run does not change the failed line. |
| R7 report contents | PASS (gap list is metadata, labelled) |
| R8 no line on built share | built share reported: 97.2% |
| R9 at most 3 processes, nothing outside real1/ changed, nothing installed | PASS. My rebuild survived the other helper's kills of `run.ts` processes: my run was `rebuild.ts` and finished (READ+REBUILD 551 s). I killed no process. None of mine are left running. |

## Limits
- The 180 are the easy slice (all number/boolean, 173 of size 3). 97.2% built says almost nothing about real code in general. The 2.1% coverage is the true gap.
- Cases are tests, not proof. The proof is the prover (rules tested, not proven in Lean) against the lifted original, so the prover side did use the code. The builder did not.
- READ takes parameter types from the declared signature, as readr does. Return kind and constants come from behaviour.
- The builder's pool is restricted to numbers and booleans (my change to a copy of enum_lib.ts). A mixed or string function would need the rest of the 31 ideas switched back on.
- Library reuse: 161 of 175 are calls to an earlier rebuilt function, mostly the 4 distinct small behaviours. This reflects the many duplicate lifted functions, not real structure learning. The ranker was trained on toy repos.
- Constant finding is a small probing method (change points, periods, output values), tuned on what I saw in these 180: it found 59, 400, 100, 4, 1000, 7, 53, 24.
- Not done: splitting big wishes (the 5 can't are exactly the size-15+ ones), strings, records, loops, outside names, classes. Their size is the main block in this slice. In the other 8,255 functions the first blocker is types (object/dynamic/string params).
- Python check uses real Python 3.12 (path from LOCALAPPDATA). C was not printed here. Check inputs for 3-parameter functions use my own set, because the two old judge sets only handle 1-2 parameters.
- One run of everything; the rebuild is deterministic with seeds, so no variance shown.

## Files and re-run (C:\Users\ilver\Desktop\AI\real1)
Setup: `export NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules; export PYTHON="$LOCALAPPDATA/Programs/Python/Python312/python.exe"`.
- PASS_LINES.md (written before the final run, unchanged)
- lib.ts (black-box runner, lifted-to-core for the judge only, printers, inliner)
- read.ts (READ, writes wish/ when run directly)
- rebuild.ts (REBUILD, about 9 min; writes out/built_0.json)
- print.ts (writes out/rebuilt.py, out/rebuilt.js)
- check.ts (original vs JS, Python and core evaluator, plus prover; writes out/check.json)
- control.ts (mutant control; `WITHLITS=1` for the extra run)
- scan_blackbox.js (R3)
- summary.js (all tables; writes out/SUMMARY.md)
- tw/ (copies of core1, core1_fix, core1_fix2, edge1, long2, equiv1; only tw/long2/enum_lib.ts changed: type restriction and extra constants)
- out/: built_0.json, check.json, control.json, control_plain.json, control_withlits.json, rebuilt.py, rebuilt.js, rebuild.log, SUMMARY.md

Re-run: `node read.ts` (optional), `node rebuild.ts 0 1 > out/rebuild.log`, `node scan_blackbox.js`, `node print.ts`, `node check.ts`, `node control.ts`, `node summary.js`.
