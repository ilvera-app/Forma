# PATH J REPORT: delusional inventor, learning taste/intent by itself (2026-12-06)
Plain words. Pass lines written first (PASS_LINES.md). Code in this folder (prep.py, ja.py, ja2.py, jb.py, jc.py). All proposals; only 3 tested.

## Verdict (one line)
Of the 3 tests: negotiation PASSES (with a loose-acceptance caveat), world bandit FAILS (small real gain, under the line), "own ruler" FAILS. Nothing here is a breakthrough.

## What I read (novelty check, search result lists + summaries only, no full papers)
Emergent-communication (speaker/listener, compositional languages: AAAI 2019 blocks-world, 2012.05011, 2206.04751). Teacher-student curriculum / learning-progress bandits (Matiisen 2017, Portelas 2019). Interactive program synthesis (Udupa/Gulwani POPL 2017; Mayer et al. UIST 2015). Plus what earlier fork reports list (DreamCoder, Stitch, LILO, POET, AlphaDev). No search found "emergent language over exact program worlds" (could be a gap or my search was shallow).

## Idea table
| # | name | meaning | exists already? | test | verdict |
|---|---|---|---|---|---|
| 1 | Negotiation | intent = dialogue: Doer proposes, Asker only judges + gives one counterexample | Yes (CEGIS, interactive PBE) | J-A, real pool | PASS (caveat) |
| 2 | World bandit / failure-driven practice | pick which world to ingest by what the machine failed on | Yes (TSCL, active selection) | J-B, real pool | FAIL (+1.5 pts, line 3) |
| 3 | Own ruler | learn from exact judge to predict program size without searching | Partly (circuit-size features) | J-C, exact bool world | FAIL |
| 4 | Co-evolving languages | speaker/listener invent a code for boolean functions; judge scores rebuilds | Yes in general, not on exact program worlds | untested; cheap: accuracy vs message length against plain codebook (k-means) | untested |
| 5 | Compression-only reward, exact judge as gate | only reward = shorter total description of the task stream | Yes (DreamCoder/Stitch); our E5 library already failed | untested | untested, low prior |
| 6 | Curiosity on own prediction errors | probe where a learned behaviour predictor is most wrong | Yes (active learning); our T3 best-question did this exactly | not run (duplicate of T3) | skip |
| 7 | Metric from equivalence alone | learn a code distance from "same / not same" only | Contrastive learning; N2-A failed on real code | exact-world version untested | untested |
| 8 | Dreaming | replay own failures as new tasks (neighbours of failed targets) | Yes (DreamCoder dreams, hindsight relabel) | J-B is a small version of this (failure-driven) | FAIL as tested |
| 9 | Concept exchange economy | concepts earn only on held-out gain | Close to E5/C market | untested | untested |
| 10 | Evolving the evaluation | evolve the probe set that best separates held-out libraries | Yes (test-suite reduction) | untested; cheap on the 450 probes | untested |
| 11 | Adversarial taste critic | critic must tell minimal from equivalent non-minimal programs | New glue, T1 says real taste not predictable | untested (needs rewrite generator) | untested |
| 12 | Search over worlds (op sets) | choose primitives so tasks get shortest | Known (basis choice); needs a learner to mean "improve fastest" | untested | untested |
| 13 | Symmetry-quotient taste | prefer programs that respect discovered symmetries | partly (symmetry features used in J-C) | inside J-C | FAIL inside J-C |
| 14 | Input types from behaviour | cluster probe inputs by how they split the pool; types appear unlabeled | Predicate invention, partly | untested | untested |
| 15 | Intent round trip | describe program by k answers, rebuild, faithful if equal | = T3 | not run | skip |

## Ranking (cheapest decisive first)
Ran: J-A, J-B, J-C. Next in line: 10 (evolved probe set), 4 (Lewis game vs codebook), 14 (input types).

## Test J-A: negotiation (real pool, 3,343 functions, 300 targets, only targets that have a twin outside own package family: 61% of pool)
Twin = agrees on >= 90% of probes. Mean rounds until accepted:
| strategy | mean | accepted <= 10 rounds |
|---|---|---|
| P0 popularity only | 20.3 | 36% |
| R random reveal | 2.63 | 97% |
| N negotiation | 1.86 | 99.7% |
| Q best-question (top-100) | 4.68 | 90% |
| Q2 best-question (top-1500, 60 probes) added after seeing Q was weak | 3.0 | 96% |
Lines: JA1 pass, JA2 pass (vs Q and vs Q2), JA3 pass. Kill (P0 round 1 >= 60%): not hit (35.7%).
Stricter twin 98%: N 1.91, R 5.51, Q2 4.17, P0 21.3; on the 203 "hard" targets (popular first guess rejected) N 2.35, Q2 5.69, R 7.67.
HAND CHECK (10): 4 of 10 first-round accepts were weak: "strip-indent" / "klona" accepted by "clamp" (near identity on our probes). So the probes are weak and "accepted" is loose; the non-trivial part is the hard subset. Why N wins: the asker's counterexample is a point where the proposal is wrong, which is more informative than the doer's own best split under soft scores. Not proof of real-human intent. Note: Q was weaker than random R, so I added Q2; Q2 is still weaker than N.
Verdict: PASS on the written lines; real caveat on acceptance looseness; the asker here is a perfect judge (humans are not).

## Test J-B: world bandit (families as worlds, 10 seeds, budget 600 functions)
Coverage of unseen query functions: random 50.3, biggest-first 47.0, novelty-greedy 52.1, failure-driven 53.6, oracle 57.2 (headroom oracle - random 6.9, kill not hit).
JB1: failure-driven beats best baseline by +1.5 points (line 3) although it won 10 of 10 seeds. FAIL. JB2: +3.3 over random (line 5). FAIL.
Deviation to note: tie-break by novelty was a tiny weight (1e-6), not exactly "ties". First version was too slow and replaced by a faster one with the same rule.
Verdict: real but small gain; not the +3 I demanded. Not rounded up.

## Test J-C: own ruler (exact bool world, train sizes <= 8, test 9 vs 10)
AUC of "size 10" vs "size 9": entropy 0.48, ANF terms 0.61, essential vars 0.61, linear regression on those 0.654, learned boosting on 40 structure features 0.623 (shuffled 0.47). JC1 (>= 0.70) FAIL. JC2 (beat best baseline +0.05) FAIL (below it). Not trivial (best baseline < 0.90).
JC3 random split R2: learned 0.98 vs baseline 0.21, but this is inflated: functions that are the same up to renaming variables have the same size and sit in both train and test. Not counted as a pass.
Verdict: structure features do not tell size 9 from 10; the world's true ruler cannot be read off cheaply.

## What would make me drop this line
No decisive win beyond J-A. J-A is the only pass and it is the oldest idea (counterexamples).
## 3 best next ideas
1. Make J-A honest: stronger probes (so "clamp" does not accept everything) and a noisy/tolerant asker.
2. Idea 10: evolved probe set, held-out libraries (cheap).
3. Idea 4: Lewis game vs plain codebook in the exact boolean world.
Processes: all mine ended. Disk fine.
