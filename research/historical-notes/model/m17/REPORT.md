# M17: SUM sort ("one of num|str|bool|list|record|null|absent") + real-shaped training data (2026-11-24 night)
(Written by a helper agent; saved by the main session. Main session re-ran final_summ.py test_nt: matches.)

## Summary
1. New abstract SUM sort in the concept language: type test, per-shape case split, inject; ANY = the sum of shapes that do not fail. Two evaluators agree on 11,496 cells.
2. Real-shaped data engine: 42,000 toy items copying the REAL concepts' signatures and statement mix (union share 57% vs real 58%).
3. COVERAGE of real held-out concepts the model can even express: no-twin whole-repo 16% -> 40% (2.5x); all held-out 12.5% -> 62.4% (5x).
4. Main test (83 no-twin concepts from never-seen repos): right on untouched rows 27.7% (old decoder 1.2%) BUT the wrong-spec control gets 25.3%: most are constant outputs. Non-constant: 3 vs control 1: NOT shown.
5. On all held-out real concepts (twins incl.): non-constant right 47 of 226 vs control 3 (old 10): real-shaped data doubles the hits, mostly on concepts with twins.
6. Pass lines: C1 C2 C3 D1 D3 PASS; D2 (control) and D4 FAIL.
7. Honest verdict: real code is now EXPRESSIBLE (x2.5-5), the model finds type tests and identity-on-any concepts; on truly NEW real concepts it is still not better than chance.

## Files (model/m17/)
PASS_LINES.md, sorts.py, m17lib.py, gen17.py, data17.py, train17.py, eval17.py, ts/eval17.ts, ts/srv17.ts, out/.
