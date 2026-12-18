# INTG1 REPORT: does what the machine understands grow with memory? (2026-12-07/08)
Plain words. Pass lines were written first (PASS_LINES.md) and not moved. Everything is a PROPOSAL tested in a simulation: the "human" is a program with made-up mistakes (assumptions as in g3). No real person.

## Verdict (one line)
Understanding grows with the LOGARITHM of memory, not linearly: every doubling of memory adds about 5.5 points of "wishes with a near twin" (21% at 600 units, 46.5% at 14,100). Questions do not fall, the right-rate stays about 90%, "nothing fits" honesty is NOT good enough, and intent entries did NOT help. Pass lines: C1 C2 C3 E4 pass; Q1 Q2 Q3 N1 N3 E1 E2 hand-check FAIL.

## What I read (web search summaries only, I did not read full papers)
- Singh and Gulwani (CAV 2015, FlashFill/PROSE): a learned ranking cut the examples needed from 4.17 to 1.48 per task; 74% of tasks from ONE example. Gulwani and Jain 2016: ambiguity of the example spec is THE core problem; ranking plus asking the user. Matches what I see: false friends.
- Downey, Dumais, Horvitz (SIGIR 2007, Heads and Tails) and Nielsen Norman logs: queries follow a heavy Zipf tail; in one site log 83% of queries were used once, and the single-use ones made 3x the traffic of the top 10. So a head library covers some wishes and the tail never ends.
- Good-Turing: the chance that the next request is UNSEEN is about (things seen exactly once) / (requests seen). I tested this below: it fits.
- CLINC150 (Larson et al. 2019): in-scope intent accuracy 96%+ but all methods are weak at detecting out-of-scope requests. Same weakness I see for "nothing fits". I found no source that measures accuracy against the NUMBER of intents.

## Setup
Memory = G2 verified units: 14,732 units (10,291 behaviour classes) with fingerprint on 1,863 probes plus my run of the 254-input edge battery (14,732 of 14,871 ran; 139 dropped). Edge run is under node --permission, no writes, no children, cleared env, no network. Test targets: 400 random units (dev 200 for the nothing-fits rule). Target and its family (same package, repo, author, scope, dependency link either way) and near copies (4-gram overlap > 0.5; checked for the first 600 twins) are removed. Strong twin = 98% on probes and on edge inputs. Sizes: 600 to 14,132 (everything left). **There is no 20k: G2 has no more units.** Loop = g3 loop (best question, open question, 3 checks, start from the name words), re-written for 400 question inputs (250 probes + 150 edge) and G2 units. The loop ran on 250 test targets (150 at 10k and all). This is a NEW pool (G2 units), so numbers are not the g3 pool.

## Curve data table
| memory N (units) | classes | clusters | concept words | coverage strong98 [95%] | near 90% | loop right 0% noise | right 10% / wrong 10% | questions 10% | right 20% | false friend with twin, 10% | nothing-fits ok on no-twin | false nofit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 600 | 554 | 509 | 316 | 21.2 [17.9,24.7] | 44.9 | - | - | - | - | - | - | - |
| 1,200 | 1,065 | 955 | 500 | 27.2 [23.2,30.9] | 50.0 | 92.2 | 92.2 / 7.8 | 11.1 | 84.4 | 7.8 | 67% | 4.7% |
| 2,400 | 2,027 | 1,782 | 782 | 32.5 [28.4,36.7] | 54.0 | 92.7 | 93.9 / 6.1 | 10.6 | - | 2.4 | 68% | 3.7% |
| 3,600 | 2,948 | 2,551 | 1,008 | 36.0 [31.6,40.5] | 56.9 | - | - | - | - | - | - | - |
| 5,000 | 3,950 | 3,380 | 1,220 | 38.4 [34.0,43.0] | 59.0 | 90.5 | 90.5 / 9.5 | 11.7 | 88.4 | 7.4 | 70% | 3.2% |
| 7,500 | 5,695 | 4,810 | 1,540 | 41.5 [36.7,46.1] | 61.3 | - | - | - | - | - | - | - |
| 10,000 | 7,353 | 6,182 | 1,832 | 43.8 [39.2,48.7] | 62.4 | 96.8 | 95.2 / 4.8 | 10.8 | - | 3.2 | 61% | 9.7% |
| 14,132 (all) | 9,926 | 8,261 | 2,200 | 46.5 [41.8,51.0] | 64.5 | 91.3 | 87.0 / 13.0 | 11.3 | 88.4 | 11.6 | 64% | 7.2% |
Notes: coverage = share of the 400 targets with a strong twin in a random library of that size (10 draws; 1 draw at "all"). Loop columns: targets that HAVE a twin in that library (64, 82, 95, 62, 69 targets; so each % has about +-7 points of noise). Questions = asked + 3 checks, g3 rule. Nothing-fits rule (tuned on DEV only, raw arm): stop after 2 rejected commits; commit only if the answers are explained >= 50% and near-twin mass >= 0.3. The loop's right-rate with a twin is NOT in the 97-99% of g3: here it is 87-97% (g3 pool was easier and had its twin by construction).
Targets with no twin: 74% (1,200) to 54% (all) of targets.

## Growth fit (step 4)
- Coverage = 5.51 points per doubling [4.71, 6.36], R2 = 1.000 on 8 sizes. Gain per doubling by step: 5.9, 5.3, 5.9, 5.1, 5.4, 5.5, 5.4 (last three within +-30%: C2 PASS for "linear in log N").
- Linear in size fits worse (R2 0.83) and the gain per 1,000 units FALLS: 9.9, 4.4, 2.9, 1.7, 1.3, 0.9, 0.65. So NOT linear in memory. The owner's goal (linear) is not met by plain units.
- Plain meaning: 60% coverage needs about 76,000 units, 75% about 500,000, 90% about 3.3 million IF the log line holds (NOT measured; a log line cannot hold forever; it is only the fit).
- Good-Turing works: share of units in a one-unit cluster vs share of targets with no twin: 72/73 (1,200), 66/68 (2,400), 59/62 (5,000), 53/56 (10,000), 49/54 (all). The no-twin share is predicted by "seen once" within 1 to 4 points (always a bit under). So the long tail is the reason: new clusters keep appearing (distinct clusters grow almost linearly: 0.58 per unit) but each new cluster is a rare wish, so the share of REAL requests it covers is small.
- Questions: slope 0.09 per doubling [-0.64, 0.87] (11.1 at 1,200, 11.3 at all). Q3 FAIL: more memory does not mean fewer questions, and not more either.
- What would make it compound (all UNTESTED proposals): (1) fill the tail on purpose: when the loop says "nothing fits", ask for the missing function and add it (grows exactly the missing mass); (2) compositions (decomposition K2: g after f) turn N pieces into about N^2 reachable behaviours; I did NOT test this; (3) cluster-level answers: one named, tested concept per cluster so wishes are met by the concept, not a unit.

## Pass lines
| line | result |
|---|---|
| C1 coverage +10 points | PASS: +19.3 points [16.2, 22.6] from 1,200 to all |
| C2 growth law | PASS as "linear in log N"; NOT linear in N |
| C3 shuffled control | PASS: shuffled target outputs find a strong twin in 0.0% |
| Q1 right >= 95% at 0% noise every size | FAIL: 92.2, 92.7, 90.5, 96.8, 91.3 |
| Q2 right >= 90% and wrong < 5% at 10% noise every size | FAIL: right 92.2/93.9/90.5/95.2/87.0; wrong 7.8/6.1/9.5/4.8/13.0 |
| Q3 fewer questions with more memory | FAIL: flat |
| control always-wrong human | PASS: right 0.0% |
| N1 nothing-fits >= 80% of no-twin targets | FAIL: 67, 68, 70, 61, 64% |
| N2 false nothing-fits <= 10% | PASS: 4.7, 3.7, 3.2, 9.7, 7.2% |
| N3 wrong commit on no-twin <= 20% | FAIL: 33, 32, 30, 39, 36% (g3 always-commit: 100%) |
| E1 entries fewer questions >= 10% at >= 3 sizes | FAIL: -1.0, -4.1, -2.2, -2.4, +1.0 % of raw; every 95% range contains 0 |
| E2 nothing-fits honesty +5 points | FAIL (all size: entries 72.4 vs raw 74.1) |
| E3 controls | not reachable (no gain to compare); but wrong entries HURT: shuffled +1.6 to +2.0 questions and -5 to -9 points right at 1,200/5,000/all |
| E4 builder deterministic, incremental = full | PASS: 3 batches and 1 batch give the same sha256 on 14,732 units |
| Hand check 20 sessions >= 16 honest | FAIL: 12 of 20 (see below) |

## False friends (coordinator's question)
False friend = commits to a near twin (>= 90% on probes) that is NOT a strong twin (fails on the edge inputs). g3 always-commit rule, targets WITH a twin, 10% noise:
| N | 1,200 | 2,400 | 5,000 | 10,000 | all |
|---|---|---|---|---|---|
| false friend with twin | 7.8% | 2.4% | 7.4% | 3.2% | 11.6% |
| plus extra max-disagreement question | 6.2 | 3.7 | 9.5 | 4.8 | 8.7 |
Trend: +0.95 points per doubling [-1.5, +3.4]: no proof it grows, no proof it does not (the sample is small). Extra question: +0.3 points [-1.1, +1.6] pooled over the five sizes (n=372), costs 1.85 more questions: it does NOT prevent false friends. Why: the extra question separates near-twins on the question inputs, but the human's "yes" on one input does not separate a 98.5% twin from a 97% one; you need the edge input that splits them (for example Japanese letters, empty text). The honest fix is a question chosen from the edge battery for the committed pair (not tested). Of all sessions 17-25% end on a false friend because no-twin targets commit to a near twin: 27-31% of no-twin targets (the loop commits to a near twin, not to a nothing-fits).

## Entries (step 3) and what they did
Built for all 14,732 units (entries/entries_all.jsonl, 8,557 clusters): fingerprint, 8 defining inputs, 17 tested string laws (3.2 laws hold on average), nearest twin (64% have one) with difference, cluster id (leader = first earlier class that is a mutual strong twin; ids never change), concept name from the names in the cluster (good: "capitalize first" 109 units, "unescape html" 81, "round ceil" 101; bad: a 472-unit blob "strip format" of functions that return the text nearly unchanged, and "url email" 226). The loop used them for: a concept-name prior (request words matched against the whole cluster's names, family removed) and laws as extra yes/no questions. Result: no gain (table above). Laws were almost never the best question, as t3 said. The real entry is better than a shuffled one, so the content is not garbage; it just adds nothing over raw names plus behaviour. Plain-words difference sentences were built by a node step for 220+ units (all 14.7k not done: it was too slow on the busy PC; the function diff_sentence() is in entries/entries.py).

## Hand check of 20 sessions (hand_sessions.txt; size 5,000, 10% noise; NOT random: quotas 8 right commits, a few wrong/false-nothing-fits, no-twin cases)
- 8 right commits read well (e.g. "lower case": 10 questions, commits to lowerCase, difference line true).
- 3 false "nothing fits" while a twin exists (basename, toArray, isValidDecimalFormat): a wrong human "no" in the checks twice. Bad.
- 4 true "nothing fits" on no-twin targets (snake case, screaming kebab, str, separated): honest and the closest function was named. 
- 5 no-twin targets where it committed anyway: 2 to a near twin (slugify differs on Japanese text, base64 decode differs) and 3 to a non-twin (noop). Bad.
So honest ending 12 of 20. FAIL. The sample is biased toward bad cases by my quotas; the table numbers above are the fair ones.

## What this does NOT show
- No real human. Mistakes are random; real ones repeat.
- Request = the target's own name words (generous). No docs. No other function shapes (numbers, lists, objects).
- Twins counted by recorded probes + 254 edge inputs, not proof. Near-copy check only for first 600 twins per target.
- Library sizes from random subsets of one pool; 10k and all use 150 test targets, others 250. One library draw per size in the loop runs (coverage has 10 draws). Ranges are over targets only.
- Sizes below 20k only. The log line beyond 14k is an extrapolation.
- nothing-fits rule has 3 numbers tuned on 150 dev targets at 5,000 (raw arm); the entries arm used the same rule on test (a separate rule tuned for entries gave a worse test score, so I did not use it).
- Entries diff sentences: 220+ units, not all.

## 3 best next ideas (untested)
1. Close the tail on purpose: when the loop says nothing fits, ask for the missing function, store it with a full entry; measure coverage vs number of such repairs (should be steeper than the log line).
2. Composition: test whether pairs g(f(x)) of memory units cover the no-twin targets (decomposition K2). This is the only idea here that can bend log into something faster.
3. Fix honesty: edge-battery question aimed at the committed pair (false friends) and a "two different wrong checks" rule instead of majority of 3 (false nothing-fits).

## What would make me drop this line
If composition (idea 2) covers under 5% of the no-twin targets AND hand-curated repairs do not beat the log curve, then entries on plain units are a dead end; stay with the log line and make memory cheap instead.

## Files (fork_az/guided/intg1)
PASS_LINES.md, REPORT.md, analysis.txt (all cells), fit.txt, ff.txt, cover.json, e4.json, hand_sessions.txt, entries/ (entries.py builder, README.md, entries_all.jsonl), edge_run.py + edge_units.js (edge battery + laws), build.py, prep2.py, cover.py, sim2.py, run_sim.py, analyze.py, fit.py, ff.py, hand.py, res/ (per-cell results).
## Machine rules kept
Idle priority, at most 2 python workers, node only under --permission (no writes, no children), network blocked, cleared env. No money, no Ilvera OS, nothing in e2e/pv4/night*/Lean changed; G2 only read. My processes ended. Disk C above 20 GB (about 90 GB free).
