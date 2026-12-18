# LOOP3 pass lines (written BEFORE any result, 2026-12-10)
Base from loop2: 48 of 1,802 usable units (2.7%) rebuilt (480 stored + 300 fresh exact, 20 overfit).
Real code only from stored outputs or node --permission (fresh.py). Accepted = exact on all 480 stored AND exact on 300 fresh (run on the real unit).
## A real code
- A0 usable pool broadened: report share of the 10,109 each representation can ever cover (string, int/bool, list, object, mixed/throw).
- A1 helper library: atoms = rebuilt units of OTHER packages (whole-library holdout), compose f(g(x)); PASS if >= 10 new units AND controls (shuffled-atom control gives 0 new, own-package atoms excluded).
- A2 regex primitives + regex synthesis (enumerate patterns by size, verify on examples): PASS if >= 40 new units. Control: same search against shuffled targets gives ~0 matches on 480.
- A3 options: only ONE stored argument exists (single text input). Options cannot be learned from stored inputs; reported as not testable unless a unit's default is the behaviour. No pass line (honest).
- A4 state/early exit, A5 nested loops, A6 rle/digit sum/base conv: each PASS if >= 5 new units; else reported as FAIL with cause.
- Cumulative target: >= 10% of 1,802 (180 units) PASS; stretch 20% (360). Overfit rate (match 480, wrong fresh) reported per step.
## B bigger algorithmic problems
- B1: fast exponentiation, binary search, integer sqrt, merge sort D&C, sieve, run-length, matrix-vector found from small spec and exact at large sizes with SELECT/IF + MERGE primitives. PASS per problem if exact on sizes beyond spec (exhaustive or random with 10^5+ draws). Report cost and what blocks.
- Controls: wrong program rejected; random programs of same size do not fit spec; spec-at-one-size overfits.
## C aid reduction
- For each hand-given item, try discovery; PASS per item if the discovered item reproduces the given one's results (units or tasks) within 90%. Aid index per component reported.
## D every failure: classified, >= 1 variation tried, re-measured. No rounding up.
Resources: <= 2 processes, BelowNormal, <= 4 GB, disk > 20 GB.
