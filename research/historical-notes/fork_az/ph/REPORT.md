# PH: words -> predictable spec (2026-12-07). INCOMPLETE. Short plain words.

## Answer in one line
On this pool, a spec made from the sentence does NOT find the right function better than plain words or the name. It is about as good as a random guess. The frozen Qwen adds nothing over the rules (but only 36 Qwen targets finished).

## What is NOT finished (honest)
- Qwen ran on only 38 of 407 planned sentences (36 concept targets). It is slow (~17 s per sentence). I stopped it. All Qwen numbers are small-sample.
- The 30-spec hand check (P13) was NOT done. No number for it.
- Examples (ex rows) and round-trip laws: in the language, NOT tested.
- Paraphrase p3 meaning drift: NOT hand-checked.
- P7/P8/P9/P10/P12 verdicts below are read from numbers by me, not hand-verified.

## Setup (pass lines in PASS_LINES.md, written first)
Pool 3,343 functions (2,128 behaviour classes). Spec = type + laws from a closed list of 11 text laws + holes. Matching uses only tested law results. Group-held-out: rules and few-shots made from dev only; 104 labelled test targets in 30 concept groups. Bootstrap 95% bounds.

## Results (files: RESULTS.txt, eval_log.txt)
Concept retrieval (score = mean 1/rank, higher is better, chance 0.001):
| arm | score |
|---|---|
| RAW sentence word overlap | 0.205 |
| NAME only | 0.289 |
| SPEC-RULE | 0.004 |
| SPEC-RULE, shuffled sentences | 0.001 |
- P1 FAIL (rule - raw = -0.20, bounds -0.26..-0.14). P2 FAIL (-0.29). P3 technically above shuffle (+0.003, 0.001..0.005) but this is chance level: FAIL in practice.
- P5 (spec removes candidates then words rank) FAIL: -0.0005 (-0.014..+0.011), no gain.
- Qwen (36 targets): 0.004; vs RAW -0.20 FAIL; vs NAME FAIL; vs shuffle +0.0016 (-0.0002..0.0034) FAIL; Qwen - rule +0.0008 (-0.0006..0.0023) = P6 FAIL. Qwen+RAW is worse than RAW (-0.11).
- Self-class retrieval (report only): NAME 0.68, RAW 0.30, RULE 0.03. Names leak, so this favours words.
- Why: most sentences are package descriptions, not function docs (2,481 of 3,343 use package text); 60% of rule specs are empty with a hole. Laws are weak (t3 said the same).

Honesty (test sentences, rule, n=2,520):
- Holes: 82% have a hole; every empty spec carries one (P8 rule part PASS). Qwen: 97% parseable, 10.5% off-vocabulary, empty specs without hole exist (P8 Qwen: parse PASS on 38, hole rule FAIL).
- Invented laws (stated, tested false): rule laws 22.8%, types 29%; "bool" claims 100% false because the pool has NO bool functions (pool filter needs >=3 outputs; a limit). P7 (<=5%) FAIL for rule. Qwen on 38: laws 83% false (24 claims), types 9%. FAIL.
- Spec removes a median 65% of the pool (rule) when it says anything: P9 PASS, but it also removes the true target in 19% (rule) and 37.5% (Qwen, 32 targets).

Stability (same spec for paraphrases; key = type + laws + hole yes/no):
- Rule: p1 synonym swap 87%, p2 wrapper 100% (all test, n=2,520). On 38: p1 79%.
- Qwen (38): p1 95%, p2 68%, p3 79%. P10 (>=90%) FAIL for Qwen on p2/p3; rule fails p1 on non-empty specs (60%). Rule p2 is 100% only because the wrapper keeps the words.

Questions after the spec (max-disagreement, unique class): without spec 2.27 mean (250 targets). Rule: 2.30 vs 2.34 = no gain (ratio 0.99), target lost in 19.2%. P11 FAIL, P12 FAIL. Qwen (32 targets): ratio 0.91 on kept targets, but lost 37.5%. FAIL.

## Verdict
The spec idea gives a checkable, closed form with explicit holes, and the holes work. But on real pool functions the stated laws are mostly empty or wrong, do not identify the function, and cut no questions. Frozen Qwen-0.5B adds nothing over keyword rules here, and invents more laws. Plain words or the name beat both. Next (untested proposals): use function-level docs only, let laws be chosen by information, include examples and run them.

Files: PASS_LINES.md, docs.py, common.py, spec.py, para.py, qwen_run.py, evalph.py, docs.json, qwen_out.jsonl (38 rows), RESULTS.txt. No process left running (Qwen stopped); the monitor waiter is stopped with the session. Nothing outside fork_az/ph changed; no downloads, no money.
