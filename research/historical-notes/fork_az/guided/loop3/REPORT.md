# LOOP3 report (2026-12-10). Short, plain. Every number comes from a script in this folder.

## One line
Real code: 345 of the 1,800 old usable units (19.2%) are rebuilt exactly (480 stored + 300 fresh, real code run under node --permission); 396 (22.0%) if you accept units that only differ on the empty input or on throws. Loop2 had 48 (2.7%). BUT most of the jump comes from a big hand-written op library (see "Honest limits"), not from loop discovery. Bigger problems: fast exponentiation, integer sqrt, binary search, merge sort found; sieve, matrix power, prefix doubling NOT done.

## Speed (the owner asked: ultra fast)
The first version (Python) was too slow: one phase ran over 1 hour and used 7 GB, never finished. Rewrite in JS (native JS regex, same semantics as the real code) with a trie over 16 probe inputs and lazy checking: a candidate program is run on probe 1 only; if no target unit has that output, it stops. Most candidates die after one run.
| stage | wall time (one process) | candidates checked | units gained |
|---|---|---|---|
| depth 1 (6,719 ops) | 2 s | 6.7 K | 234 |
| + terminals, list ops | 22 s | 14 M | 180 more (414) |
| + list map/join pipelines | 155 s | 163 M | 152 (566) |
| + depth-2 strings, split-map-join, depth 3 | 1,500 s total | 1.7 G | 112 (678) |
| regex synthesis library (824 K patterns) | 1,508 s | 0.44 G | 24 (17 of them in the first 15 s) |
| helper library (2 rounds) | 42 s + 45 s | 15 M | 50 |
| loop schemas | 39 s | 6 M | 7 |
| example-driven constants | 521 s | 0.43 G | 130 |
| numeric/bool fits | 99 s | - | 74 |
Per rebuilt unit: whole base run 2.2 s and 2.5 M candidates and 136 full checks (480 inputs each) per unit on average. First 395 units cost 0.06 s each; the last 704 s of the base run bought 2 units. The real-code fresh check takes about 2 minutes for 700 units.
Where speed is lost: (1) deep stages with no new units (depth 3 regex-regex-basic, basic-synth 1,000 s for +6); (2) hits on already rebuilt units are still counted (12 M wasted hits); (3) Python rewrite never needed once JS was used; (4) per-unit example-driven search is the only per-unit cost that grows linearly with unsolved units.
Not shown: any timing for an LLM. I did not measure one.

## Part A real code, step by step (pass lines first: PASS_LINES.md)
Pool: 5,224 units with string/int/bool/list-of-string outputs and no throws (51.7% of 10,109). Cannot ever be covered by this representation: objects 1,892 (18.7%), float/NaN numbers about 830 (8%), mixed/throw/undefined about 2,100 (21%).
Old 1,802 pool (1,800 present). strict = exact on 480 stored AND 300 fresh incl. empty strings. edge = exact except on the empty input or on throw cases (the 480 stored contain NO empty input; 38 of 300 fresh are empty and many real functions return a default or throw on ''). overfit = matches 480 stored, wrong on non-empty fresh.
| step | new units (broad pool) | old pool: rebuilt | strict | strict+edge | overfit | cumulative % of 1,800 (strict / +edge) |
|---|---|---|---|---|---|---|
| 1 base DSL, depth <=3 (hand-written op library) | 678 | 348 | 284 | 329 | 19 | 15.8 / 18.3 |
| 2 regex synthesis library | +24 | 362 | 295 | 340 | 22 | 16.4 / 18.9 |
| 3 helper library (atoms of OTHER packages, 2 rounds) | +50 | 384 | 314 | 362 | 22 | 17.4 / 20.1 |
| 4 loop schemas (nested, early exit, window, dp, base conv) | +7 | 386 | 316 | 364 | 22 | 17.6 / 20.2 |
| 5 example-driven constants | +130 | 417 | 343 | 394 | 23 | 19.1 / 21.9 |
| 6 helper round 3 | +4 | 419 | 344 | 395 | 24 | 19.1 / 21.9 |
| 7 numeric/bool fits | +74 | 420 | 345 | 396 | 24 | 19.2 / 22.0 |
Union with the 55 loop2 fold/map matches: 420 (23.3%). Broad pool: 967 rebuilt = 702 strict, 134 empty-only, 10 throw-only, 121 overfit (12.5% of rebuilt; old pool 5.7%).
Non-trivial only (most common output < 90% of the 480 and output differs from input on >= 5%): old pool 336 strict of 1,597 = 21.0%.
Controls: outputs shuffled across the input order (I/O pairing broken), same search: 0 rebuilt through depth 2 (48,771 verifications). Helper control: atoms replaced by random compositions of the same length: +9 vs +47 learned. Stored-only is not enough: 121 units matched all 480 stored and failed fresh.
Pass lines: A0 done. A1 helper library PASS (+47 >= 10; control not zero: 9, so net +38). A2 regex synthesis FAIL (+24 < 40; only 18 of them exact fresh, 6 overfit). A3 options: NOT TESTABLE, only one stored argument; the stored behaviour is the default-option call. A4/A5/A6 (state/early exit, nested loops, rle/digit sum/base conversion/dp): FAIL as separate lines, +7 together (3 look real: trimWithZeroWidth, formatAuthorityUri, isArrayIndex; the others are coincidence like stripEmojis = keep chars that are palindromes). Cumulative >= 10%: PASS (19.2% strict). Stretch 20%: PASS only with edge cases (22.0%); strict 19.2% misses by 0.8 points.
Numeric/bool fits: 74 gained, 30 exact, 12 edge, 32 overfit (43%). Some are memorisation (a hash equal to one stored input). Treat those as not real.
Failure causes of the 1,380 unsolved old-pool units (primary cause, trivial-on-stored first): helper/closure call 506, regex 383, near-identity on stored inputs 119, extra params 109, split/join 84, constant-ish 73, plain 54, case mapping 29, string api 9, lookup 7, early exit 4, nested loop 2, require 1. Broad pool unsolved 4,257: helper/closure 1,548, constant-ish 934, regex 531, extra params 372, plain 295, near-identity 252, split/join 153, other 172. "Constant-ish" and "near-identity" (1,186 units) mean the stored inputs never exercise the real behaviour (for example center(input, length) with length undefined echoes the input): the data cannot distinguish them. The variation "call through a twin" found 0 (twins of rebuilt units were already rebuilt).
Project consistency demo (not bugs, just a view): 31 function names have >= 4 rebuilt units; all 31 have several different behaviours across libraries (titleCase 13 units = 13 different programs, snakeCase 13, capitalize 12 units 8 programs). Programs are shared little: 967 rebuilt units = 794 distinct programs.

## Part B bigger problems (spec at small width/size, test large; engine big/eng2.c, eng3.c, bigsearch.py)
| problem | found? | cost | exact check | what it needed |
|---|---|---|---|---|
| fast exponentiation mod 2^w | YES: R0 = R0*select(bit_p(Y), R1, 1); R1 = R1*R1 | enumeration to size 7 (94 K) x 95, seconds | 5,596 checks, w=6 exhaustive + random to 64 | SELECT + MUL. Control: spec at w=2 only: 9 fits, 8 overfit; w=3 alone: 1 fit, exact |
| integer sqrt | YES: T = R1 or (1<<q); R1 = select(X < T*T, R1, T) | 3,533 x 176 K pairs | w=8 exhaustive + random to 64 | step count W/2 GIVEN; bitwise method |
| binary search (lower bound) | YES: mid=(lo+hi)>>1, lo=select(A[mid]<X, mid+1, lo), hi=select(A[mid]<X, hi, mid) | 2.3e9 combinations, 270 s | n<=300 random: 1 of 44 spec-fitting programs exact (43 overfit) | needed the library of promoted boolean pieces (159) as one-size leaves; without it product too big |
| merge sort divide and conquer | YES (halves + merge), also insertion sort (head/tail + insert) | 42 candidates, 3 s | n<=150 random | merge GIVEN; with only concat/interleave NOT found (selection-sort-like with min only) |
| absolute difference | YES at size 8 when borrow flag of own sub is a leaf | 1.2 M states, 23 s | formula identity | no order primitive: none up to size 8; min/max: size 7 |
| sieve, prefix doubling | NOT attempted beyond sizing: need array writes and nested loops | - | - | missing primitive (array store) |
| matrix power / fast Fibonacci | NOT done: needs 4 registers, product about 1e13 | - | - | search size |
| run-length | in A only as a given op; not discovered | - | - | - |

## Part C aid reduction
| item | result |
|---|---|
| char classes | DISCOVERED from stored data (cluster characters by what units delete): digit, lower, upper, whitespace exact; punctuation 27 of 29 (two singletons '-' and '_'). The distance threshold 0.75 was picked after looking (0.6 gave 3 classes). |
| literal / replacement pool | naive diff mining FAILED (noise: letters from case-changing units). After excluding permutation/case units and letters: top strings are ' ', '-', '_', '\', '.', '/', '--', '"', ','; recovers 8 of the 11 given non-empty strings. Example-driven constants (per unit mining) then gave +130 units. |
| order primitive | derived rule "borrow flag of own sub is a primitive" finds absdu; without it nothing to size 8 |
| regex patterns | hand list (370 patterns) plus enumerated library by size (824 K); enumerated adds only +24 |
| op set / string library | NOT reduced: 6,700 hand-written string ops remain the biggest aid |
| tokenizers, case policies, ladder rule, number pool, cex | not tried |

## Honest limits
1. Biggest caveat: step 1 alone gives 15.8%, and step 1 is my hand-written library of 6,700 string/list/number ops plus patterns. So the jump from 2.7% to 19.2% mostly measures how many real functions are ordinary compositions of standard string operations, not how well loops are discovered. Loop schemas added only 7 units.
2. Fresh check uses the same unit runner and 300 fresh inputs; edge behaviour on the empty string is only counted as "edge", not as exact.
3. The numeric fits and example-driven constants take constants from the unit's own examples; the fresh check is the guard (9 of 130 and 32 of 74 overfit).
4. Binary search spec fits are mostly wrong (43 of 44).
5. Time on my side: about 3 hours after the restart; all processes stopped.

## Files
fork_az/guided/loop3/: PASS_LINES.md, progress.md, js/ (dsl.js ops, search.js engine, stage2-6, fresh_run.py, fresh_verify.js, classify.py, solved1..7.json, verified7.json = per unit program + fresh result), big/ (eng2.c eng3.c bigsearch.py t_*.py dc_sort.py), ext/ (python first version, charclass.py, litpool*.py).
