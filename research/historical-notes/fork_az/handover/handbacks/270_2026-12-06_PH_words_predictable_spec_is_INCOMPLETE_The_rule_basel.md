time: 2026-12-06T23:07:16.048Z
source: agent-ae85c0bee0054ba47.jsonl
(helper output, saved verbatim; not owner text)

PH (words -> predictable spec) is INCOMPLETE. The rule baseline is fully tested, but Qwen was only partly run and the hand check was not done. Full report: C:\Users\ilver\Desktop\AI\fork_az\ph\REPORT.md. Pass lines (written first): PASS_LINES.md. Numbers: RESULTS.txt.

Short answer: a spec made from the doc sentence does NOT find the right function better than plain words or the name. The frozen Qwen2.5-Coder-0.5B adds nothing over keyword rules, and it invents more laws.

What was done:
- The spec language is closed: output type, 11 text laws, holes. The "ex" slot exists in the language but was not run.
- Matching uses only the tested law results of each candidate.
- Doc sentences come from JSDoc, falling back to package description. Only 797 of 3,343 are function-level docs.
- The split is group-held-out: rules and few-shot examples came from dev only. There are 104 labelled test targets in 30 concept groups.
- The rule baseline ran on all 2,591 test functions.

Results:
- **Concept retrieval** (score = mean 1/rank; chance about 0.001):

| arm | score |
|---|---|
| NAME only | 0.289 |
| RAW sentence word overlap | 0.205 |
| SPEC-RULE | 0.004 |
| SPEC-RULE, shuffled control | 0.001 |

- P1 (rule vs raw words) FAIL: difference -0.20, bounds -0.26..-0.14.
- P2 (rule vs name) FAIL: -0.29.
- P3 (rule vs shuffled sentences): above the shuffle by 0.003 (0.001..0.005), which is chance level, so FAIL in practice.
- P5 (spec removes candidates, then words rank the rest) FAIL: -0.0005 (-0.014..+0.011). The spec adds nothing to words.
- Qwen (only 36 targets finished): score 0.004. It loses to raw words and to name (both FAIL), is not clearly above its shuffled control (P4c, bound -0.0002), and is not better than the rules (P6 FAIL, +0.0008 with bounds -0.0006..0.0023).
- **Self-class retrieval** (report only): NAME 0.68, RAW 0.30, RULE 0.03. Names leak into the candidate text, so this favours words.
- **Holes:** 82% of rule specs carry a hole. 60% of rule specs are empty, and every empty one carries a hole (rule part of P8 PASS).
- **Qwen format:** 97% of its specs parse. 10.5% use off-vocabulary words, and some empty Qwen specs have no hole (P8 Qwen: parse part PASS, hole part FAIL).
- **Invented laws** (stated, then tested false on the target):

| source | laws | types |
|---|---|---|
| Rule | 22.8% | 29% |
| Qwen (24 law claims, 38 specs) | 83% | 9% |

  P7 (line was <= 5%) FAIL for both. Every "bool" claim is false because the pool has no bool functions (the pool filter needs at least 3 distinct outputs). That is a pool limit.
- **Spec removes the true target:** rule 19%, Qwen 37.5% (32 targets).
- **Stability across paraphrases** (same type, same laws, same hole yes/no):
  - Rule: synonym swap p1 87% (79% on the 38-sentence subset), wrapper p2 100%. The wrapper keeps the words, so 100% is by construction.
  - Qwen (38 sentences): p1 95%, p2 68%, p3 79%. P10 (>= 90%) FAIL for Qwen on p2 and p3, and for the rule on p1 once empty specs are excluded (60%).
- **Questions after the spec** (max-disagreement, mean questions to pin one class):
  - No spec: 2.27 on 250 targets.
  - Rule spec: 2.30 vs 2.34 on the targets it keeps (ratio 0.99), and it loses the target in 19.2%.
  - Qwen, 32 targets: ratio 0.91 on kept targets, but it loses 37.5%.
  - P11 and P12 FAIL.
- Why it fails: most sentences are package descriptions, not function docs, so many specs are empty. Laws are weak identifiers, the same as t3 found.

NOT finished, so no verdicts:
- Qwen ran on only 38 of 407 planned sentences (36 concept targets, 32 for the questions test). It took about 17 s per sentence. I stopped it, so all Qwen numbers are small-sample.
- The 30-spec hand check (P13) was not done.
- The 15 paraphrases were not checked by hand for meaning drift.
- Examples (ex rows) and round-trip laws were not tested.

Machine rules: the Qwen process was stopped. I ran no third-party code; docs were read as plain files. No downloads, no money, nothing outside fork_az/ph changed.
