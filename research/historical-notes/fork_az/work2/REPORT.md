# REPORT: E2b sense test v2 (fork Arena), 2026-12-06
Pass lines were written first: PASS_LINES.md (sha256 of code and lines saved in sources.sha before the run).
Main run: 10,000 compositions, FRESH seed 7310481 (one run, no re-run). Extra replicate seed 7310482 (not used for the verdict).
Files: sense2.c (generator + fast test), ref2.py (independent reference), summ2.py (tables), hand.py (examples), main.tsv/ref_*.tsv (rows), summary_main.txt.
Before the run I tuned the generator on debug seeds 3, 4, 5 only (more table rows, fewer weak laws). It is written in PASS_LINES.md as an amendment. Nothing was changed after the official run.

## Result table (main run)
| Line | Needed | Got | Result |
|---|---|---|---|
| (1) real combinator at root | 100%; >=6 root kinds >=5% each; ill-typed 5-15%; fanout >=5% of well-typed | 100% by construction; 9 real kinds, each 9.8-10.7%; ill-typed 7.88%; fanout 11.6% | PASS |
| (2) agreement with independent exact method | >= 95%, 0 false contradictory, 0 missed | 8738/8738 = 100%; 0 false; 0 missed; 0 witness failures (3136 sensible witnesses re-checked); min size and count equal on every sensible one | PASS |
| (3) sensible share and spread | >= 10%; >=5 of sizes 3..8 each >=5%; no kind >35%; >=5 kinds >=5% | 31.36% (3136). Width-1 sizes 3/4/5/6/7/8 = 30.4/21.2/18.8/15.0/8.9/5.7%. Biggest kind: fanout 17.0%. 8 kinds >= 5% | PASS |
| (4) second solver on ALL contradictory | all agree | 474 contradictory: z3 unsat 474, CaDiCaL (pysat, on z3 CNF) unsat 474, C 2-SAT contradictory 474, C direct brute search size<=8 found 0 functions. All non-contradictory (8738): z3 sat 8738 | PASS |
| (5) hand check 30 sensible + 15 rejected | no wrong verdict | I found none (see below) | PASS (with limits below) |
Replicate seed 7310482: agreement 8756/8756 = 100%, 0 false contradictory, 456/456 contradictory in all solvers, sensible 32.9%, same size and kind spread. Same result.

## How the test now works (and what changed from the failed one)
- Same world (6 boolean inputs). Fast test bound B=8 and the reference bound B=8 are the SAME definition of "has a short program" (min tree size <= 8). The old failure was a budget mismatch (7 vs 8). Now the bound is part of the definition, not a hidden mismatch.
- Contradiction is checked over ALL 2^64 functions (or pairs for fanout): C 2-SAT (fast), z3 (unbounded), CaDiCaL on z3's CNF. The rest uses my own Python enumeration of all 27,234 functions of size <= 8 (checked equal as a set to the C table), own parser, own semantics (one semantics code run in numpy and in z3).
- Type gate is now non-trivial. Width 1 (one bit out) and width 2 (pair, made by fanout, optional relation le / neq between the two outputs). Mismatched widths and inverse are rejected: 788 (7.9%). filter = restrict, map = on (change of inputs). INVERSE and MAP over lists are NOT well-typed in this world (a boolean function has no inverse; no lists here). I did not build a list or permutation world. Said plainly: inverse stays always-ill-typed.
- Redundancy is now general: any root kind (not only both-chains) neutralises each direct part (top, or bot for either).

## What the numbers say, and where they are soft (no rounding)
- 100% agreement is real but partly by design: both sides use the same definitions and the same bound. What is independent: the code, the contradiction proof over all 2^64 functions, and the second SAT solver. Shared: the intent meaning (my reading of each combinator) lives once in Python for numpy and z3, once in C. A wrong reading in both would not be caught. The three C paths (compiled, direct, brute) and Python agree.
- Verdict mix: trivial 47.7%, sensible 31.4%, ill 7.9%, redundant 5.6%, contradictory 4.7%, unrealized 2.7%. Few unrealized because every hidden target has size <= 8, so satisfiable almost always means realizable. So the "unrealized" gate got only 274 tests. 
- The either kind is mostly trivial (871 of 1043), restrict mostly trivial (861 of 1041): the second branch makes things easy. Unary kinds (restrict/on/dual/pipe_not) can never be "redundant" by the neutral-child rule (0 cases): "every part load-bearing" says nothing for them.
- Cosmetic combinators: 899 of 3136 sensible (28.7%) are a unary combinator around ONE atom (e.g. dual(table)); that is just another table. With at least one binary combinator (both/either/fallback/cond/fanout) anywhere: 2237 (71.3% of sensible, 22.4% of all 10,000); binary at the root: 1823 (18.2% of all). The line asked >=10% with a real combinator at the root: true even by the strict count (18.2%), but about a quarter of the sensible ones are wrappers.
- "Sensible" depends on B=8. Of 523 width-1 intents called redundant (size<=8 view), z3 over ALL functions says 364 do need every part (redundant only inside the small world) and 159 truly have a part that adds nothing. Of the 2604 width-1 sensible ones, z3 says all parts are needed in 2604 (no failure).
- Fanout sizes (sum of two programs + 1) go 5 to 17, so fanout is outside the 3..8 spread (judged on width 1 as pre-registered).
- Fanout is only a pair of functions; with relation none it is a plain product.

## Hand check (45 examples, seed 20261206 for picking; list printed by hand.py)
Sensible (30): every one has a witness program that meets the intent under the independent semantics, and tiny functions (size <= 2) fail every one of the width-1 ones. I read in full and checked by hand: pipe_not(4-row table) with witness (x0 or x3): all 4 rows hold; dual(10-row table) with witness (x2 and not x5): rows 110000, 010100, 100101 hold; the rest I verified by program only. Of the 30, 7 are a unary combinator around one table (cosmetic) and 6 are fanouts of two tables. I did not find a wrong verdict.
Rejected (15): contradictory #7660 two tables disagree on row 100000 (0 vs 1): right. #270 fanout[le](selfdual ; between(w15,w31)): self-dual has exactly 32 ones, the second output has at most 31, and f1 <= f2: right, impossible. #523 table row 111110 is 0 in the cond table and 1 in the outer table: right. #6194 pipe_not(above) forces f=0 where w=1, table wants 1 at rows 110001, 010101, 111011, 000111, all inside w: right. Unrealized (3): random 17-row tables, expected solutions about 27234/2^17 = 0.2: plausible. Ill-typed (2): inverse and a width mismatch: right. Trivial (3): constants / x2 meet them: right. Redundant (3): all pin count 1-2 functions so a part is not needed: plausible; I did not hand-prove each part.
Limit: I could not read 17-row tables as plain meaning one by one; those are "plain" only in the sense that rows and laws are what they say.

## Interesting share (reported, no pass line)
Of 3136 sensible: synergy (whole harder than each part alone) 661 = 21.1%; identifiable (1..20 realizations of size<=8) 1465 = 46.7%; learnable band (0<f<1) 784 = 25.0%; ALL THREE 85 = 2.7% of sensible = 0.85% of all 10,000. By kind (all three): fallback 33, fanout 15, both-chain 11, pipe_not 11, dual 7, cond 5, map 3. Replicate: 3.4% of sensible, 1.13% of all. So "interesting" is rare: about 1 in 100 random compositions.
## Learnability band
Solver = random small programs (6 tries x 2000 samples). Among sensible: easy (f=1) 1355, hard (0<f<1) 784, f=0 997. Reading rule fixed beforehand: useful if >=20% in the band (25.0%: yes) and mean fraction falls with size: size 3 .997, 4 .969, 5 .263, 6 .143, 7 .010, 8 .000: yes. Trivial: all f=1 (4768). Contradictory (474) and unrealized (274): all f=0. So the band separates easy from hard well; it does NOT separate impossible from too-hard: f=0 holds 748 impossible plus 997 sensible (possible but the random solver never hits). To tell those apart you need the exact check (2-SAT/z3), not the solver. The band mostly tracks min size (a stand-in for size): not independent evidence.

## Plain verdict
E2b PASSES all five pre-registered lines, on a fresh seed, and again on a second fresh seed. Contradiction calls are exact and confirmed by three solvers. Caveats that matter: the agreement is partly by shared definitions; about 29% of sensible ones are wrappers around one table; "interesting" is only ~1% of all compositions; inverse/list-map are not typed here (needs another world). This is a boolean toy world; it says nothing about transfer to real functions (E7).
