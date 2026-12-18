# M18: learned + proven new moves, proven bloat cleanup (2026-11-24 evening)
(Written by a helper agent; saved by the main session. Main session re-ran check.py: SUMMARY FAIL (as reported; core line P4 failed by 0.2 points; stretch lines P7, P9 failed). Safety lines all PASS.)

## Summary
1. 101 new moves PROVEN in Lean (91 really new): mined from data (Ruler style + gap mining) + seeds + 6 hand moves (flagged separately).
2. Proof-trail share on 159 (spec, built) pairs: 69.2% -> 73.0% (+3.8; stretch +10 FAILED). Mined-only from the other half: +0.6 (P4 FAIL).
3. Asked moves: not(le) flip proven for text and never-NaN numbers (FALSE for NaN: correctly NOT proven in general); eq(slen a, 0) = eq("", a) and div(a,2) = mul(a,0.5) proven; a*3 = a+a+a true but not proven (overflow lemma missing).
4. 4 of the 12 right-but-unproved real E89 items now proven; the 3 truly wrong stay unproven.
5. SAFETY: 0 of 600 planted false rules, 0 of 41 false folds, 0 of 442 mutants accepted; 0 of 564 trail checks differ.
6. BLOAT: decoder pieces 2,014 -> 1,597 nodes (-20.7%) with proven rewrites (stretch -30% FAILED); 0 behaviour changes.
7. Pass lines were set after one exploration run (noted).

## Files (model/m18/)
PASS_LINES.md, check.py, MOVES18.md, M18Lib.lean, ProofsM18.lean, lib/, out/. `python check.py` (~90 s).
