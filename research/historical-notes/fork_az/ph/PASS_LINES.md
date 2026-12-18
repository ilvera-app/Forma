# PH pass lines (written BEFORE any result). All designs are PROPOSALS. FAIL = FAIL.

## Setup (fixed now)
- Pool: the 3,343 one-text-input functions of fork_az/taste/t3 (2,128 behaviour classes). Laws: the 45 tested laws of night7/a (tested, not proved).
- Doc sentence of a function: first sentence of its own JSDoc/comment if it reads like prose, else the first sentence of its package.json description, else README sentence. (docs.py, common.py). Package descriptions describe the package, not always the function: a limit.
- Group-held-out: dev = functions whose concept group hashes to 1 of 4 (labelled) or whose package family hashes to 1 of 4 (unlabelled) (md5 rule in common.py). I read/tune rules and write few-shot examples ONLY from dev. Test = the rest. 107 labelled test functions in 33 concept groups; ~2,590 test functions in all.
- Spec language (closed): (spec text -> OUT (law L)* (ex "in" "out")* (hole "words")*). OUT in {text,bool,number,list,?}. L in a closed list of 11 text laws + 4 output types taken from laws.js (idempotent, involution, length-preserving, never-longer, never-shorter, case-insensitive, ignores-outer-space, output-lowercase, output-uppercase, commutes-with-reverse, only-input-chars). Round-trip-with-X is in the language but NOT checkable on this pool (needs a partner function); it is not tested. Examples (ex) are in the language; README examples exist for ~9% of packages only at package level; NOT run, NOT tested.
- Matching a spec to a candidate uses only the candidate's tested law results (no names). A candidate that violates a stated law/type is "out"; unknown law = not removed (lenient, as t3).
- Arms: SPEC-RULE (deterministic keyword rules), SPEC-QWEN (frozen Qwen2.5-Coder-0.5B base, few-shot, greedy, no training), (a) RAW = sentence vs candidate text (name + package name + source identifiers, comments stripped), IDF-weighted overlap; (b) NAME = target's function name (package name if no name) vs same candidate text; (c) SHUF = sentences shuffled across targets (control), for every arm.
- Ties are ranked by the average rank inside the tie (no free luck, no pessimism).

## Q1 identification (concept retrieval, labelled test functions that have >=1 same-group partner; hit = any same-group function; score = mean 1/rank among all pool candidates except the target; 95% paired bootstrap over targets)
- P1 SPEC-RULE beats RAW: difference of score > 0 with lower bound > 0.
- P2 SPEC-RULE beats NAME: same.
- P3 SPEC-RULE beats its SHUF control: same (control must stay near chance).
- P4 SPEC-QWEN vs the same three (P4a,b,c).
- P5 ADD-ON: RAW restricted to candidates that SPEC does not rule out beats RAW alone (lower bound > 0). (Does the spec add anything to words?)
- P6 SPEC-QWEN beats SPEC-RULE (lower bound > 0). If not: "the frozen model adds nothing over rules" is the answer.
Same questions repeated on self-class retrieval (rank of the target's own behaviour class among 2,128; all test functions that have a sentence) as Q1b, report only (words of the package name leak into RAW, so RAW is expected to win there).

## Q2 honesty of the spec (all test sentences)
- P7 invent-a-law: among stated laws/types, share that the target is TESTED to violate <= 5% (rule and Qwen each). Also report share verified true and share unknown.
- P8 holes: report share of specs with a hole, with no law at all (empty), and Qwen share not parseable / off-vocabulary. PASS if Qwen parseable >= 95% and every empty spec carries a hole.
- P9 informative: a stated law is only worth something if it removes pool members: report mean share of pool removed by a spec; PASS line: median spec with >=1 law removes >= 20% of the pool.

## Q3 predictability (same spec for paraphrases)
- 3 paraphrases per sentence: p1 synonym swap (rule table), p2 wrapper ("Use this to ..." style rewrite), p3 Qwen few-shot paraphrase (greedy). I check 15 paraphrases by hand for meaning drift.
- P10 exact same spec for original vs each paraphrase >= 90% (rule and Qwen each). Control: raw-word overlap (Jaccard) between original and paraphrase sentence is reported to show how different the paraphrases are. Note: rules are tuned by me, the p1 table is also by me: rule stability is expected to be high by construction.

## Q4 questions after the spec (t3 max-disagreement, unique class, cap 60; targets = test functions, one per class)
- P11 targets kept (spec did not rule them out) >= 95%.
- P12 mean questions with spec filter <= 0.8 x mean questions without (t3 baseline ~2.6); among kept targets only, and also report with lost targets counted as 60.

## Q5 hand check
- P13 30 specs (SPEC-RULE 15, SPEC-QWEN 15, random test, seed fixed) read by me against the sentence: share "every stated claim supported by the sentence" >= 80%.

## Early kill
- K1: fewer than 50 labelled test targets with a partner -> report Q1 as under-powered.
- K2: if SHUF control for SPEC arms is better than chance by lower bound > 0 -> test broken, stop and report.
- K3: Qwen cannot load or generation needs more than ~4 GB RAM -> report rule arm only.
