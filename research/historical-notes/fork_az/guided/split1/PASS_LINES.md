# SPLIT1 pass lines (written 2026-12-10 ~10:00, BEFORE any result)

Idea under test (main's proposal): find the split of a big wish by an exact FACTOR TEST against a library.
T = f(g(x)) for some f  iff  for all inputs a,b: g(a)=g(b) => T(a)=T(b).
Method "factor-peel": keep (D = current values, t = target as a function of them). For every library g: does t
stay a function of g (test above)? Keep only g that LOSE information (fewer distinct values). Rank (default: most
collisions first), step, recurse with a small beam. Finish: t is a library function (exact lookup), or t = f2(f1(.))
with f1, f2 from the library (2-part meet-in-the-middle). Every final program is checked on ALL inputs.

Known before running (by construction, stated now): the test only sees cuts where information is LOST.
- If a part re-reads the original input (BLUR1's chains: part(prev, x)), every g passes: the test says nothing.
- If a part is a bijection (loses nothing), the test cannot tell it from any other bijection.
So I expect: good on lossy chains, bad on bijection-heavy chains, useless on BLUR1's re-reading chains.

Worlds: U16 = one 16-bit input (65,536 inputs), parts = random size-3 expressions over (prev, 1);
        X8  = two 8-bit inputs (65,536 inputs), first part over (x, y, 1), later parts over (prev, 1).
Irreducible filter: every part changes the values; no two neighbouring parts merge into a <= 3-op library function
on the values they meet; the composite is not a <= 3-op library function. (Long chains could still be shorter than
nominal; I report found sizes.)

P1 split FOUND, U16 random-part chains (BLUR1 end-only line): PASS if >= 80% of 4-part AND >= 50% of 8-part chains
   are solved exactly within 20 s.  "Big" line: >= 50% at 16 and at 32 parts, and time vs parts fits linear better
   than exponential.
P2 vs baselines on the same chains: flat end-only search (bottom-up enumeration, 20 s) and split GIVEN (by
   construction). PASS if factor-peel solves >= 2x as many as flat at 8 parts.
P3 families separate, never averaged: lossy-only chains, bijection-only chains (expected FAIL), X8 chains,
   BLUR1 re-reading chains (expected: test is blind; I count passing candidates, not a solve rate).
P4 ranking ablation: most-collisions vs least-collisions vs random order, same chains.
P5 GROWTH (curriculum, parts drawn from a hidden pool of bigger parts, size 4-5, not in the start library):
   each solved task adds its found parts. PASS if (a) solve rate on held-out longer chains rises over rounds and ends
   >= 20 points above a control library of the same size made of random behaviours, (b) time per solved held-out
   task falls as the library grows, (c) leak check reported: held-out targets' own parts removed from the library.
   Reuse from a shared pool is BY CONSTRUCTION (tasks are built from the same pool); labelled so.
P6 Soundness: 0 wrong final programs (all 65,536 inputs). Required for every run.
Failures stay failures. Nothing is rounded up.
