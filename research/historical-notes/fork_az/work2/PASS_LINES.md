# PASS LINES for E2b "sense test v2" (written BEFORE any run), 2026-12-06
Rule: a miss is a FAIL. No rounding. One pre-registered run: N=10,000 compositions, FRESH seed 7310481.
(Old runs used tiny seeds like 1 and 9; this seed was never used. A replicate seed 7310482 may be run
afterwards and is reported as extra only; the pass/fail verdict is the main run.)
Code: sense2.c (generator + fast test), ref2.py (independent reference: z3 + sat solver + numpy), summ2.py (tables).

## World and meanings (fixed now)
Boolean functions of 6 inputs (64 rows). Search bound B = 8 (min tree size <= 8; 27,234 functions; this is also the DEFINITION of "has a short program").
Types (the type gate S0): width 1 = one bit out. width 2 = pair of bits out, made only by FANOUT(A,B) (f=(f1,f2), f1 meets A, f2 meets B;
optional relation: none, le (f1<=f2 everywhere), neq (f1 differs from f2 on every row)). So fanout is well-typed. FILTER = restrict, MAP = on
(a pointwise change of the inputs: flip/swap/complement); both are real combinators here. INVERSE is NOT well-typed in a fixed-width boolean
world (a function is not a bijection), so it is always rejected; real "map over a list" / "inverse" need a list or permutation world: not done, stated.
Combinators: both, either, fallback, cond, restrict(filter), on(map), dual, pipe_not, fanout. Neutral parts: top (accepts all), bot (accepts none).
Atoms: rows, monotone, antitone, sym, indep, selfdual, complement-inv, flips, below, above.
Verdict order: ill-typed > contradictory > unrealized > trivial > redundant > SENSIBLE.
- ill-typed: width mismatch (e.g. both of a width-1 and a width-2 intent), inverse.
- contradictory: no function at all (all 2^64, or pairs) meets it.
- unrealized: satisfiable, but nothing of min size <= 8 meets it.
- trivial: width 1: some function of size <= 2 meets it, or more than 10% of the 27,234 do. width 2: some pair with both sizes <= 2 meets it.
- redundant: neutralising a part leaves the set of size<=8 realizations unchanged. Parts = the conjuncts of the root both-chain, or the direct children
  of any other root (neutral = top, but bot for either); for fanout also the relation, and each child must itself not be redundant.
- SENSIBLE: none of the above.
Learnability solver (reported, not a pass line): random programs of size 1..8 (random trees), 6 attempts x 2000 samples; fraction of attempts that hit a satisfying program.

## Generator (fixed now, NOT to be tuned after seeing results)
A hidden target (min size uniform 3..8). Root kind: 8% ill-typed (half width mismatch, half inverse); else uniform over 9 kinds (both-chain of 2-4 parts, either, fallback,
cond, restrict, on, dual, pipe_not, fanout). Always a real combinator at root (never a bare atom). Children: atom 50%, else a random W1 combinator (depth <= 3 total).
Each atom is true of its (transformed) target with probability 88%, else random (so contradictions happen). Either's second side and fanout's second target are random.

## Pass lines
(1) Generator: 100% of compositions have a real combinator at the root (checked by counting root kinds); at least 6 different root kinds occur >= 5% each among all 10,000;
    type gate non-trivial: ill-typed share between 5% and 15%, and fanout (width 2) makes up >= 5% of well-typed ones.
(2) AGREEMENT. Fast test (C: type check, exact 2-SAT/DNF compile, scan of size<=8 functions, counts) vs INDEPENDENT reference (ref2.py: own parser, own semantics,
    z3 over ALL 2^64 functions for contradiction and for unbounded witness checks, own numpy enumeration of size<=8 functions for the rest) on the final category.
    Denominator: well-typed compositions the fast test did not call contradictory. PASS: >= 95%. Also: 0 false "contradictory" (fast says contradictory, reference finds a function),
    and 0 missed contradictions (reference z3 unsat, fast not). Also every fast SENSIBLE witness program must satisfy the intent under the reference semantics (0 failures).
(3) SENSIBLE share >= 10% of all 10,000, with min sizes spread: at least 5 of the 6 sizes 3..8 each >= 5% of the sensible ones; no root kind > 35% of the sensible ones;
    at least 5 root kinds each >= 5% of the sensible ones; every sensible one has a real combinator at the root (true by construction, counted).
(4) SECOND SOLVER on ALL contradictory verdicts in the sample (not a subsample): z3 says unsat AND a different solver (CaDiCaL via pysat on the CNF of the same intent)
    says unsat AND the C 2-SAT says contradictory AND no size<=8 function satisfies by direct semantics. Every contradictory one must be unsat in all of them. Any disagreement = FAIL.
(5) HAND CHECK: 30 sensible and 15 rejected examples, translated to plain meaning by me, with verdicts written down in REPORT.md. Pass = I find no wrong verdict among them;
    if I find a wrong verdict it is reported as a failure of this line.
## Also reported (no pass line)
- share of sensible that is "interesting": synergy (min size of the whole > min size of each of its parts alone) AND identifiable (1..20 realizations of size<=8)
  AND learnable (0 < solved fraction < 1).
- does the learnability band separate easy (fraction 1) / hard (0<f<1) / impossible (contradictory or unrealized: fraction 0 always)? Reading rule fixed now:
  "useful" only if >= 20% of sensible fall in 0<f<1 AND mean fraction falls as min size rises. It cannot tell impossible from too-hard at f=0: reported as such.
- unbounded (z3) check of "every part load-bearing" vs the bounded (size<=8) one: how often they differ.
Machine rules: Idle priority, <= 2 processes, outputs < 100 MB, delete scratch.

## AMENDMENT (still before the official run; debug seeds 3 and 4 only, 300 and 600 compositions, never the official seed)
- First debug run showed 60% trivial (rows were too few/lopsided and below/above too common). Generator fixed BEFORE the official run: rows atoms use 6..20 rows with balanced 0/1 target values;
  below/above chosen only ~20% of the time among laws. Nothing else changed; these generator values are now frozen.
- Size spread in line (3) is judged on WIDTH-1 sensible ones (sizes 3..8). Fanout (width 2) sizes are a sum of two programs plus 1, so they are reported apart.
- Min size shown for fanout = size of first program + size of second + 1.
- The fast test and the C direct "brute" path share the redundancy helper for fanout (documented); the independent reference (ref2.py) recomputes everything by itself.
