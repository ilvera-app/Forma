# LC1 pass lines (written BEFORE any model run; the request set, gold and code for the data were already built, no model result seen)

Setup (fixed now): 408 requests (354 clear, 54 ambiguous) over the 20 frozen libraries. 4-fold test over LIBRARIES: 20 libs split in 4 groups of 5; every request is answered by models that never saw its library (train on 15 libs, test on 5; pooled over the 4 folds). Hyper-parameters are fixed in the code before the run (no tuning on test libs): L0 logistic C=0.3, pair model depth 3, "some" threshold 0.5, ask model balanced logistic with threshold 0.5.
Two modes: TEACHER-FORCED (each level gets the GOLD previous level; measures that level alone) and CASCADE (each level gets the model's own previous level; end to end).
A pass needs every line of its row. "Almost" is a fail.

| level / item | measure | PASS line | must also beat |
|---|---|---|---|
| L0 kind (keep/fix/safe/perf/change) | accuracy, clear set, teacher-forced = cascade | >= 0.85 | template rules baseline |
| L0 scope size (one/some/all) | accuracy | >= 0.85 | template rules baseline |
| L1 functions | exact set match, teacher-forced | >= 0.75 | word overlap AND name matching (strictly higher) |
| L1 functions | exact set match, cascade | >= 0.65 | same two baselines |
| L2 intent facts | exact fact-set match, teacher-forced | >= 0.75 | template (all facts in scope) |
| L2 intent facts | F1 over facts, teacher-forced | >= 0.85 | same |
| L3 statements | F1 of statement set (type, target, mode), teacher-forced | >= 0.90 | template compile |
| L3 statements | F1, cascade | >= 0.70 | template compile |
| L3 truth | statements claimed KEEP that the project violates (fact status not "holds", or crash seen in the audit half of the recordings) | exactly 0 | - |
| L3 truth, negative control | feed the gate EVERY candidate statement (all facts, all no-crash claims, all 181 functions): KEEP claims refuted by the audit half | 0 (a non-zero number is reported as a gate leak, not rounded) | - |
| L3 intent | KEEP claims on something the user asked to CHANGE (keep-vs-change conflict), cascade | <= 3 % of clear requests | template compile |
| Question | recall on the 54 ambiguous set (asks) | >= 0.70 | never-ask / always-ask |
| Question | false question rate on the clear set | <= 0.10 | - |
| Question | precision (asked that were ambiguous) | >= 0.60 | - |
| Question | options contain at least 2 gold readings (coarse: kind + functions) when asked correctly | >= 0.70 | - |

Reported but no pass line: per-fold spread, per-lib numbers, hand-written vs generated subsets, silent-guess accuracy on ambiguous, examples.
Known limits written now: (1) requests were written by one author (an AI helper) from README/intent text, not real users; 225 hand-written, 129 generated from frames with noise, 54 hand-written ambiguous. (2) Gold = what the author meant; the 54 ambiguous are ambiguous by design. (3) L3 "checked" = recorded cases (cp1/rec) + the in1 intent checker verdicts (real runs done earlier); "no crash" domain = the argument-kind signature most common among non-crashing recorded calls (a mechanical stand-in for the intended domain). (4) PERF and CHANGE statements are goals, not checkable by recordings; they are labelled GOAL / needs-spec and never claimed verified.

## Amendment (added after the first full run; the lines above were NOT changed)
Run v1 = exactly the set-up above. Run v2 = changes made AFTER seeing v1 (post-hoc, so its numbers are less clean): (a) L0 = encoder logistic + bag-of-words logistic averaged; (b) function specificity features; (c) ask model gets name-overlap features and its threshold is picked on out-of-fold scores of the training libraries (limit: false-question rate <= 8 %); (d) candidate readings for the question use name relatedness + public flag (written after reading v1 questions); (e) no-crash claim needs >= 60 recorded cases in the gate half (v1: 10; chosen after the v1 negative control showed 2 leaks). Also fixed before v1 final: a gold mapping bug (5 leb128 requests mapped "unsigned encode/decode" to the signed functions). Both runs are reported.
