time: 2026-12-10T08:18:12.015Z
source: agent-a809260649555b23e.jsonl
(helper output, saved verbatim; not owner text)

LOOP3 final report. The full text is in fork_az/guided/loop3/REPORT.md. Checkpoints are in progress.md and in MASTER.md section 6. Nothing is running now.

## Result in one line
On the old 1,800 usable units, 345 (19.2%) are rebuilt exactly. Exact means all 480 stored outputs plus 300 fresh inputs, with the real code run under node --permission. If you accept units that differ only on the empty input or on throws, the count is 396 (22.0%). Loop2 had 48 (2.7%). A strict 20% stretch is missed by 0.8 points.

## Big caveat, said plainly
Step 1 alone, with no loop discovery at all, gives 15.8%. That step is my hand-written library of about 6,700 string, list and number ops plus regex patterns. So the jump from 2.7% to 19.2% mostly shows that real functions are ordinary compositions of standard string operations. It does not show that loop discovery got better. The generic loop schemas added only 7 units, and about 3 of those look real.

## Speed (the owner asked for ultra fast)
- **Python version:** it was too slow. One phase ran over 1 hour, used 7 GB, and never finished.
- **JS rewrite:** it uses native JS regex, a trie over 16 probe inputs, and lazy checking (stop at the first probe that no target matches). Candidates mostly die after one run.
- **Fast part:** 395 units in 22 s, and 566 units in 155 s.
- **Slow part:** the base run took 1,500 s on one process. It checked 1.7 billion candidates and found 678 units, which is 2.2 s, 2.5 million candidates and 136 full 480-input checks per unit.
- **Where it is lost:** the last 704 s of the base run bought 2 units. The regex synthesis library (824K patterns) took 1,508 s for +24 units, and 17 of those came in the first 15 s. 12 million wasted hits were counted on units already rebuilt.
- **Fresh check:** about 2 minutes for 700 units.
- **Not measured:** I did not time an LLM.

## Part A, per step
The old pool is 1,800 units (the 1,802 minus 2 missing). The steps were cumulative. "Strict" means exact on 480 stored plus 300 fresh. "Edge" means also accepting units that differ only on empty input or throws.

| step | new units (broad pool) | strict % | strict+edge % | overfit (old pool) |
|---|---|---|---|---|
| 1 base library | 678 | 15.8 | 18.3 | 19 |
| 2 regex synthesis | +24 | 16.4 | 18.9 | 22 |
| 3 helper library, 2 rounds | +50 | 17.4 | 20.1 | 22 |
| 4 loop schemas | +7 | 17.6 | 20.2 | 22 |
| 5 example-driven constants | +130 | 19.1 | 21.9 | 23 |
| 6 helper round 3 | +4 | 19.1 | 21.9 | 24 |
| 7 numeric/bool fits | +74 | 19.2 | 22.0 | 24 |

- **Broad pool:** it is widened to 5,224 units, 51.7% of the 10,109. Outputs can be string, bool, int or list of strings, with no throws. 967 are rebuilt: 702 strict, 134 edge on the empty input, 10 edge on throws, and 121 overfit.
- **Overfit:** 12.5% of rebuilt units in the broad pool, 5.7% in the old pool. These matched all 480 stored inputs and failed fresh.
- **Why the empty input matters:** the 480 stored inputs contain no empty string, but 38 of the 300 fresh inputs are empty. Many real functions return a default or throw on an empty string.
- **Never coverable:** with this representation, about 1,900 units (18.7%) have object outputs and about 830 have float or NaN outputs. About 2,100 have mixed, throw or undefined outputs.
- **Controls:**
  - With outputs shuffled across input order, 0 units were rebuilt through depth 2 (48,771 verifications).
  - The helper control (random same-length compositions in place of learned atoms) gave +9, against +47 for learned atoms.

### Pass lines
- **A1 helper library:** PASS. +47 against a control of 9, with atoms from other packages only. A second round gave +3 and a third +4.
- **A2 regex synthesis:** FAIL. +24 is under 40, and 6 of the 24 are overfit.
- **A3 options:** not testable. Only one stored argument exists, so options cannot be learned from the stored inputs.
- **A4, A5, A6 (state/early exit, nested loops, rle/digit sum/base conversion/dp):** FAIL as separate lines. They gave +7 together. Some of those 7 are coincidences: stripEmojis, for example, keeps only characters that are palindromes.
- **Cumulative 10%:** PASS.
- **Stretch 20%:** PASS only with the edge cases.

### Other results
- **Fits:** the numeric/bool fits are weak. 74 gained, of which 30 are exact, 12 are edge and 32 overfit. Some memorise a hash equal to one stored input.
- **Example-driven constants:** +130 units, 111 exact, 9 overfit.

### Failure causes
These cover the 1,380 unsolved old-pool units, by primary cause:

| cause | units |
|---|---|
| helper/closure call | 506 |
| regex | 383 |
| near-identity on stored inputs | 119 |
| extra params | 109 |
| split/join | 84 |
| constant-ish | 73 |
| plain | 54 |
| case mapping | 29 |
| string API | 9 |
| lookup table | 7 |
| early exit | 4 |
| nested loop | 2 |
| require | 1 |

In the broad pool, 1,186 unsolved units are constant-ish or near-identity on the stored inputs. The stored data cannot tell what they do. For example, center(input, length) echoes the input because length is undefined. A "call through a twin" variation found 0, because twins of rebuilt units were already rebuilt.

### Cross-library consistency demo
- All 31 function names with at least 4 rebuilt units show several different behaviours across libraries. For example, titleCase has 13 units with 13 programs, and capitalize has 12 units with 8 programs.
- 967 rebuilt units share only 794 distinct programs.
- This is a view of differences, not a bug list.

## Part B, bigger problems
Each was searched from a spec at small widths or sizes and tested on larger ones. The engine is a C register machine in big/eng2.c and eng3.c with SELECT and MUL. The search code is big/bigsearch.py.

| problem | result | how it was checked | what it needed |
|---|---|---|---|
| fast exponentiation mod 2^w | FOUND: R0=R0*select(bit_p(Y),R1,1); R1=R1*R1 | 5,596 checks, exhaustive at w=6, random to 64 | enumeration to size 7 (94K candidates × 95), seconds |
| integer sqrt | FOUND: T=R1\|(1<<q); R1=select(X<T*T,R1,T) | exhaustive at w=8, random to 64 | the step count W/2 had to be GIVEN |
| binary search | FOUND (mid, lo, hi in 3 registers) | exact on n≤300 for only 1 of 44 spec-fitting programs, so 43 overfit | 270 s, 2.3e9 combinations; only feasible with a library of 159 promoted boolean pieces as size-1 leaves |
| merge sort divide and conquer | FOUND with the merge primitive given (also insertion sort with insert) | random lists | with only concat/interleave it is NOT found |
| abs difference | FOUND at size 8 when the borrow flag of sub is a leaf | formula check | none up to size 8 without an order primitive; with min/max it is size 7 |
| sieve, prefix doubling | NOT attempted beyond sizing | | needs array writes and nested loops, which are missing |
| matrix power / fast Fibonacci | NOT done | | needs 4 registers, about 1e13 combinations |
| run-length | not discovered | | only a given op in part A |

Spec-size controls for fast exponentiation:
- Spec at width 2 only: 9 programs fit, 8 overfit.
- Spec at width 3 only: 1 program fits, and it is exact.

## Part C, aid reduction
- **Char classes:** DISCOVERED from the stored data by clustering characters on what units delete. Digit, lower, upper and whitespace came out exact, and punctuation 27 of 29. The threshold 0.75 was picked after I looked at the clusters; 0.6 gave only 3 classes.
- **Literal and replacement pool:** a naive diff failed because of noise. After filtering (non-alphanumeric inserted strings, units that only permute or change case removed), it recovers 8 of the 11 given non-empty strings. The per-unit example-driven mining then gave +130 units.
- **Order primitive:** a derived rule, "the borrow flag of my own sub is a primitive", finds abs difference at size 8.
- **Regex patterns:** the enumerated library adds only +24 over the hand list of about 370 patterns.
- **Not reduced:** the 6,700-op string library is the biggest remaining aid.
- **Not tried:** tokenizers, case policies, ladder rule, number pool, cex.

## Honest limits
- The caveat above is the main one.
- The fits and example-driven constants take their constants from the unit's own examples. The fresh check is the guard.
- All edge-case acceptance is shown separately from strict counts.
- Work took about 3 hours after the restart. I used one or two processes at a time, and nothing is still running.

## Files (fork_az/guided/loop3/)
- REPORT.md, PASS_LINES.md, progress.md.
- js/ holds the engine and stages:
  - dsl.js and search.js, then stage2.js to stage6.js
  - fresh_run.py, fresh_verify.js, classify.py
  - solved1..7.json and verified7.json (program and fresh result per unit)
- big/ holds the engines and tests: eng2.c, eng3.c, bigsearch.py, the t_*.py scripts and dc_sort.py.
- ext/ holds the first Python version, charclass.py and litpool*.py.
