# LOOP2 pass lines (written BEFORE any result, 2026-12-09)
Setup: copy of loop1 evaluators (lang.py, lists.py, sources.py). New: NO hand-given DO combinator. The system gets primitive ops + a generic SCHEMA SPACE and must search it:
 (S1) iterate f n times (n from a small generic set), (S2) iterate f with a parameter p changed by a generic rule (p+1, p*2, p+c, p xor c, also p>>1, p-1) and a stop rule, (S3) fold over a counter (state a, step may read x>>p: same as S2), (S4) divide and conquer f(x)=g(f(left),f(right)) with a base case, (S5) nested: outer parameter q, inner parameter p whose start depends on q.
Spec = multi-width constraint: input/output pairs of the reference at widths 2,4,8 (exhaustive) given together; the program must satisfy all at once (no flat program is searched first). Test: widths 16,32,64 (exact own judge: exhaustive at 16 bits; random+adversarial 32/64; wide judge fork_az/pe pelib on the unrolled program, both shift rules). Lists: n=2,4,8 spec; n=16..128 test.
Aid that stays (counted in the aid table): primitive op sets, schema grammar (rules, starts, stops), formula-free leaves (a, x, 1, p), list primitives, reference functions as spec generator.
## Part 1 (discover the combinator)
- P1a: >= 4 of the 12 families (invgray, parity, flp2, clp2, popcount, selnz + prefix sum, running max, all-reduce, bitonic merge, NTT butterflies mod 257, list reverse) rediscovered with NO hand-given loop combinator (schema found by search from the multi-width spec) AND exact at widths 16..64 / lists n=128. Also reported for smear, reverse (int).
- Controls (shown BEFORE results): wrong program rejected by both judges; random schemes (same space, same size) hit rate; single-width spec (w=8 only, w=4 only) must overfit (found scheme fails wider widths or not found); no-update-rule schemes (iterate n times only) must fail for tasks that need a changing parameter.
- Also reported: which generic schema was found, does it find the doubling scheme (p*2) or the linear one, per task.
## Part 2: reverse OR absdu found width-general (P2). Else say exactly what blocks (constants, op set, search size).
## Part 3: nested-loop sort of 2^k elements induced from n=2,4 (k=1,2) and exact for k up to 5 (exact = 0-1 principle, checked on all 2^n 0/1 inputs; n=32 bit-sliced all 2^32). P3.
## Part 4: >= 5 real-code (pred1/g2) loop functions reconstructed from small-input examples and generalised (480 stored inputs + fresh). P4. Real code only from stored outputs or node --permission.
## Part 5: self-driven curriculum: reach vs rounds, aid index per component, linear/exponential/saturating fit on log2(width) vs round (AICc). Reported, no line on the fit.
Resources: <= 2 processes, BelowNormal, <= 4 GB. A failure is reported as a failure. No rounding up.
