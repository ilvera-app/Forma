time: 2026-12-06T07:25:46.095Z
source: agent-a93bdfdbcb7c99ffe.jsonl
(helper output, saved verbatim; not owner text)

N7-A is done and both ideas FAIL their pass lines. Full report: C:\Users\ilver\Desktop\AI\night7\a\REPORT.md. The pass lines (PASS_LINES.md) were written before any number, and none were moved.

I used the same 183 test questions and candidates. I reproduced the raw-output baseline exactly (0.346); words are 0.329. Every choice (similarity variant, fusion weight, probe method) was made on validation inside the training set, not on the test questions.

**Part 1: 45 tested laws (not proved), run on 6,658 of the 6,845 functions.**

| line | result | verdict |
|---|---|---|
| Coverage (at least 90% of functions have at least 10 known laws) | 67.5% | FAIL |
| Early kill (validation, law minus shuffled, need +0.03) | +0.260 (0.265 vs 0.005) | pass |
| L1: law alone minus shuffled rows | +0.159 (+0.112..+0.212) | pass |
| L2: law alone MRR at least 0.20 | 0.176 (top-1 3.3%, top-5 35.5%) | FAIL |
| L3: fusion (raw plus law, weight 0.25 from validation) minus raw | +0.013 (+0.002..+0.026), 0.359 vs 0.346 | pass |
| L4: fusion minus (raw plus shuffled laws) | +0.027 (-0.023..+0.080) | FAIL, interval includes 0 |

- **Overall:** Part 1 FAILS on coverage, L2 and L4.
- **Versus words:** laws alone are far below words (-0.141, interval -0.230..-0.053).
- **Where the signal is:** the 9 output-type laws alone score 0.018, and the 36 relation laws alone score 0.165.
- **Greedy laws:** 20 laws picked greedily on train give 0.101 against 0.085 for random 20. The difference is +0.009 (-0.015..+0.037), so choosing laws is not shown to help.
- **Information only (weights not chosen on validation):** fusing at weight 1.0 gives +0.030 over raw (+0.013..+0.049). Words plus laws gives 0.359 against 0.329 for words alone.
- **Hand check:** there are only 6 law-alone top-1 hits, about 3 distinct pairs (flatten, is-number, extname). All are real same-meaning pairs, and raw outputs already found them.
- **Coverage wall:** laws exist only for string, number, array and pair inputs. Functions that take objects have no laws, and most laws are unknown for 70-90% of functions.

**Part 2: 30 smart probes (fingerprint = raw outputs on a probe subset, picked from train only).** The headline method was greedy joint-entropy, chosen on validation by a margin of 0.002.

| probes | greedy-entropy (headline) | greedy on twin queries | random (mean of 20) |
|---|---|---|---|
| 5 | 0.125 | 0.135 | 0.147 |
| 10 | 0.201 | 0.186 | 0.199 |
| 30 | 0.237 | 0.254 | 0.258 |
| 100 | 0.286 | 0.274 | 0.310 |
| 300 | 0.360 | 0.320 | 0.335 |
| all 1,262 | 0.346 | | |

- **Pass line (a):** 30 probes minus all is -0.098 (-0.154..-0.047). Required: at least -0.03. FAIL.
- **Pass line (b):** headline 30 probes minus random 30 is -0.021 (-0.064..+0.021). FAIL.
- **Validation was too kind:** it said 30 probes give 0.68 against 0.71 for all. That does not carry to the real concept groups, because the twin labels come from the full fingerprints.
- **Roughly 300 probes are needed to match the full score.** That is about 4x smaller memory, not 40x.

**Safety and housekeeping**
- All third-party code ran under node --permission with no writes or child processes, a cleared environment and the network blocked, at Idle priority.
- I started a few overlapping waiter tasks and stopped the extra ones. All my processes are finished.
- No downloads. The only thing I touched outside night7/a was reading night2/a data.
- **Disk C:** free space was 110 GB at the start and is 97 GB now, below your 100 GB line. My folder is 3.9 MB, so the drop is not from this experiment. I deleted nothing. You may want to check what else is filling the disk.

Files are in C:\Users\ilver\Desktop\AI\night7\a: REPORT.md, PASS_LINES.md, laws.js, drive.py, laws.jsonl, part1.py, part1.log, part2.py, part2.log, hand.txt, part2_probes.json.
