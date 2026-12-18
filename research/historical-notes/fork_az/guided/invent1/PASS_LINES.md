# INVENT1 pass lines (written 2026-12-09 BEFORE any result; only GROW1 numbers and gap list were read)
Question: can the system INVENT a missing interpreter fix by SEARCH with an exact judge (no human-written fix code)?
Data: GROW1/PRED1 set (10,109 real functions, 480 inputs, stored real outputs), same 5 whole-library folds, evidence from TRAIN side only, score on held-out no-twin (5,182).
Method: fixes are RULES in a small data language (JSON), composed from generic primitives (proto-chain walk, get/set with descriptors, call, construct, copy-own, template assembly). A rule is searched bottom-up; judge = newly understood positions match stored outputs. CEGIS: failing positions become counterexamples.
Accept: audit >= 99% on both halves of the 480 inputs AND on 200 fresh inputs AND on held-out library folds (rule built from train evidence only); wrong promotion <= 1% on all functions.
Pass lines:
 I1 >= 3 of the top 6 gaps closed by searched rules (audit pass) with 0 hand-written fix code.
 I2 coverage on held-out no-twin >= +3.0 points over GROW1 start (92.26), wrong promotions <= 1%.
 I3 >= 1 oracle-free grown behaviour (no call to the real host inside the model).
Controls: random rule search (same node budget), hand menu (GROW1), no-CEGIS, no-audit.
Rule: failure is reported as failure. "Hand-written" = any line in a fix; the primitives and the rule language are hand-written and are counted as aid.
