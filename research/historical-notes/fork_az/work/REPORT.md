# REPORT: fork Arena, E1 ENGINE + E2 WORLD/JUDGE (2026-12-06)
Pass lines were written first in PASS_LINES.md. Files are all in fork_az/work/. Code: numeng.c, boolenum.c, sense.c, check_bool.py, check_sense.py, lwcheck.mjs.
Short result: E1 passes everything. E2 world and judge pass. The SENSE TEST does NOT pass as written (see below). Plain words, no rounding.

## Table of pass lines
| Line | Needed | Got | Result |
|---|---|---|---|
| E1-a speed, number world (int8, 32 inputs) | >= 5M evals/s, 1 core | 13.6M/s (size 11), 15.1M/s (size 12); int32 variant 5.7M/s | PASS |
| E1-b duplicates at size 11 | >= 80% | 82.05% (438,170 new of 2,441,030 candidates). Cumulative 82.1%. | PASS |
| E1-c reproducible | same checksum | 2 runs same; -O0 build same (c6c2cbd8a1b5a31e); boolean dump byte-identical; commutative-pruned run gives same stored set | PASS |
| E1-d speed, boolean world | >= 5M evals/s | 20.6M/s (to size 12), 23.7M/s (to size 10) | PASS |
| E1-e vs exact lw1 | disagreement < 1% | number world 1000 programs: 0 differ (sizes 5-11). boolean 1000 functions: 0 differ | PASS |
| E2-a shortest program for every function size <= 8 | all | bottom-up, exhaustive: 27,234 functions of min size <= 8 (<= 10: 331,590; <= 12: 3,927,900) | PASS |
| E2-b independent check | exact | Python dedupe-DP: per-size counts equal for sizes 1-10 and min-size map equal for all 331,590 functions. Raw tree enumeration (no dedupe, 48,008 trees at size 6) counts equal for 1-6. 1000-sample: python per-assignment evaluation of the printed program equals native word, 0 mismatches | PASS |
| E2-c ladder | rich, not trivial | see below | PASS (rich) |
| E2-d (i) 0 false "contradictory" | 0 | 0 in all 4 runs. All 2-SAT models (3607 to 4847 per run) satisfy the direct semantics: 0 failures | PASS |
| E2-d (ii) agreement >= 95% | >= 95% | run A 95.23%; run B 90.50% | A pass (barely), B FAIL |
| E2-d (iii) >= 10% sensible, sizes spread | >= 10% | run A 6.71% ; run B 12.08% | A FAIL, B pass |
| E2-d (iv) 30 examples by eye | done | 30 looked at, notes below | done |
So: neither generator passes both (ii) and (iii) with the budget I fixed beforehand (fast gate looks only at functions of size <= 7). SENSE TEST = FAIL as written.

## E1 numbers
Number world: x, 0-3, neg, abs, add, sub, max, mul, int8 wrap, 32 inputs. Per size (cand / new / dup%): size 9: 169,150 / 28,246 / 83.3; 10: 644,188 / 116,833 / 81.9; 11: 2,441,030 / 438,170 / 82.05. Stored to size 11: 594,347. Whole run to size 11 takes 0.24 s. Growth about 3.7x per size.
Not the same as R5's toy (that had 377k at size 11 with int32 and 86%): my int32 replica gives 272,784 new, 86.5% dup, 5.7M evals/s. Languages differ in small details, so counts differ. Commutative pruning cuts evals by a third (72.8% dup) and stores the same set (594,347).
Honest limits: speed is one thread, short runs (under 1 s), PC otherwise quiet; "eval" = one op on 32 values plus hash and table lookup. Hash-consing: each stored program is (op, child ids); because every stored behaviour is unique, no two stored programs can have the same structure (not separately counted).
## E2 ladder (boolean, 6 vars, min size -> number of distinct functions)
1: 8, 2: 6, 3: 45, 4: 105, 5: 420, 6: 1,620, 7: 4,505, 8: 20,525, 9: 54,738, 10: 249,618, 11: 663,834, 12: 2,932,476. About 3.6x per step at first, then slower. Total 2^64 functions, so size <= 12 covers a tiny part. The world is rich (not exhausted, not trivial) and sizes 8-12 are easy for the engine (12 takes 1.7 s). Size 2 has 6 (not x_i): nothing else is new at size 2. Duplicates at size 12: 89%.
## Sense test (10,000 compositions each; solver = fast gates, brute force = independent direct semantics over all 27,234 functions of size <= 8)
Intent = set of functions of 6 booleans. Atoms: rows (table), monotone, antitone, sym(i,j), indep(i), self-dual, complement-invariant, flips(i), below(w), above(w). Combinators: both, either, fallback, cond, restrict, on (swap/flip/complement of inputs), dual, pipe_not. map, filter, fanout, inverse have no meaning in a one-bit-output world: they are rejected as ill-typed by S0 (so S0 is only a syntax check here).
Gates: S1 = exact 2-SAT over all 2^64 functions; S2 = some function of size <= 7 satisfies; S3 trivial = size <= 2 or > 10% of functions satisfy; S4 = dropping any top-level "both" part must change the count.
| run | generator | fast budget | ill-typed | contradictory | false contra | agree (well-typed, not contra) | sensible | sensible sizes 3/4/5/6/7/8 |
|---|---|---|---|---|---|---|---|---|
| A (first, as pre-declared) | original | <= 7 | 35.98% | 33.42% | 0 | 95.23% (2914/3060) | 6.71% | 170/133/132/144/92/0 |
| B | tuned generator (fewer ill, rows mostly from a hidden target) | <= 7 | 13.88% | 45.29% | 0 | 90.50% (3695/4083) | 12.08% | 306/243/230/254/175/0 |
| A8 (after the fact) | original | <= 8 | same | same | 0 | 100% | 8.02% | 170/137/133/149/95/118 |
| B8 (after the fact) | tuned | <= 8 | same | same | 0 | 100% | 15.07% | 308/254/232/285/186/242 |
I tuned the generator after seeing run A's 6.7% (B). The budget-8 runs are post-hoc and trivially agree because both paths then search the same function set; they do not count as a pass. What they do show: the disagreements in A and B are all "solver says unrealized (nothing of size <= 7) but a size-8 program exists" or a redundant-part flip.
Other checks: compiled-fast counts equal direct-semantics counts on every composition (0 mismatches in 20,000). Third implementation in Python: 100 compositions, count and min size over the 27,234 functions equal the C brute force (0 mismatches). Caveat: about one third of the "sensible" ones are a single atom (a table of rows or one law), not a real composition; with a combinator at the root: A 454 (4.5%), B 821 (8.2%), B8 1,066 (10.7%). Also the false-contradiction test can only be checked on functions of size <= 8; the 2-SAT UNSAT verdict itself is exact but unproven by a second solver (z3 not used).
## 30 examples looked at (from run A8, seed 9)
SENSIBLE (10): all look right: e.g. "dual(rows)" gives (not (or x2 (xor x1 x3))) size 6; "cond P rows rows" gives (and x5 (or x1 x3)); "both rows (dual monotone)" gives (and x3 (or x0 x4)). Four are single atoms (not combinations). 
CONTRADICTORY (6): all are piles of rows and laws that plausibly clash (e.g. case 7601 has flips x2 together with indep x1... and 'both' of rows against pipe_not of rows+indep). I could not verify every clash by eye; the 2-SAT answer is exact and no function of size <= 8 satisfies any of them.
UNREALIZED (3): satisfiable but no size <= 8 function: plausible, rows from random values.
TRIVIAL (5): "monotone" -> x0, "antitone" -> 0, "flips x3" -> x3: correct and trivially easy.
REDUNDANT (3): fine. ILL-TYPED (3): fanout, map, inverse: correctly rejected.
A weak point I saw: random rows often clash (36-45% contradictory) and many comps are one atom. The sense test works as a filter but the generator is crude.
## What this means for the fork (plain)
- Engine and exact judge: good. 15M evals/s number world, 20M/s boolean, matches the exact lw1 interpreter. The boolean world has real depth (size 12: 2.9M new functions).
- The world is NOT trivial. But brute force over size <= 8 takes 27k functions: tiny. For hard tasks use sizes 11-14.
- Sense test: exact gates work (0 false contradictions, SAT models verified). The quantity "10% sensible AND 95% agreement" did not hold at the same time with budget 7. Fix idea (proposal, untested as pass): fast budget 8 or higher, and a generator that builds real combinations (no single atoms, fewer clashing rows).
