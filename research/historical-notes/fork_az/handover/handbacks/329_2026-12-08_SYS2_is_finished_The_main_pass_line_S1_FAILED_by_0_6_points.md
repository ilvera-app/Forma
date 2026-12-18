time: 2026-12-08T09:47:01.615Z
source: agent-a019a431a0f6a4a05.jsonl
(helper output, saved verbatim; not owner text)

SYS2 is finished. The main pass line S1 FAILED by 0.6 points. The breaker clearly helps, but it does not reach the target.

**Headline.** T1 success at the pre-registered point (wrong commits <= 5%) is 29.4% [23.1,35.8], with 4.4% wrong. The line was >= 30.0 with lower bound >= 25. SYS1 got 16.9%. The same rule on SYS1-like (SYS1 behaviour run through SYS2's gate and machinery) gives 15.3%. Paired gain over SYS1-like is +14.2 [+10.2,+17.6] points.

**What was built.** Everything is in `C:\Users\ilver\Desktop\AI\fork_az\guided\system2\`; `system/` was not touched.
- **Battery.** I made 1,172 fresh nasty inputs, none in the 1,863 stored ones. They are the pd edge battery (201), literals from the pieces' sources (515), typed inputs (142) and grammar inputs (314). All 12,395 pieces were RUN on it in the node sandbox (permission mode, no writes, no child processes, empty environment). 12,337 ran. The judge's stored test inputs are untouched, so battery and judge are separate.
- **Does the battery see false friends?** Pieces that fit every pool answer but fail the judge are not identical to the target on the battery in 99.6% of cases. Correct pieces are identical in 81% and never below 98% agreement.
- **Breaker check step.** After the normal questions, it asks 4 questions (up to 4 more when the person disagrees with its best piece). They are the battery inputs that split the remaining candidates most. The simulated person answers the exact output, with 0/10/20% noise, 10% "don't know", and "don't care" on nasty inputs (dk_n 30% in the main run).
- **Self-check.** Among tied pieces, the one whose battery behaviour is the majority wins; the outlier score goes to the gate.
- **Early stop.** The harmful early stop is a switch that is now off.
- **Gate.** Boosted trees on 18 features, trained only on experience wishes. The threshold is picked on held-out libraries of the experience set, never on T1.

**Operating curve** (T1, noise 10%, 3 seeds, 95% bootstrap over libraries):

| system | point | success | wrong commit |
|---|---|---|---|
| SYS1 report | 5% | 16.9 | 5.1 |
| SYS1-like | <=5% | 15.3 | 4.4 |
| SYS1-like | <=10% | 23.2 | 7.6 |
| SYS2 | <=5% | 29.4 [23.1,35.8] | 4.4 |
| SYS2 | <=10% | 36.9 [29.8,43.8] | 9.6 |
| SYS1-like, no gate | none | 38.8 | 24.6 |
| SYS2, no gate | none | 41.4 | 14.6 |

At the 5% point SYS2 scores T2 7.1% (wrong 2.4%) and T3 6.2% (wrong 5.1%). Afterwards on T1 (optimistic, not pre-registered), best success with wrong <= 5% is 30.8%.

**Pass lines:**

| line | result |
|---|---|
| S1: success >= 30 at wrong <= 5% | FAIL (29.4, lower bound 23.1) |
| S2: success >= 34 at wrong <= 10% | PASS (36.9) |
| S3: no-gate wrong <= 10% at success >= 36 | FAIL (14.6%, down from 24.6%) |
| S4: >= 50% of the false-friend targets caught | FAIL |
| S5: removing early stop cuts wrong by >= 3 | PASS (-3.2 [-5.4,-1.0] without gate) |
| S6: honest "nothing fits" >= 90% on unsolvable | PASS (94%) |
| S7: leak test (name words deleted) change <= 3 | FAIL by 0.2 (-3.2; shuffled-answer control 0.0% success passes) |

- **S4 detail.** I count 40 hard false-friend targets, not ~45. Wrong commits among them fall from 34.2% to 17.5% without the gate, which is 49% fewer. With the gate they are 12.5% for both SYS1-like and SYS2.
- **Control.** Battery answers taken from another target give 1.1% success, so the breaker really uses the right answers.
- **Other settings, same gate:** noise 0% gives 35.6% success (wrong 5.8%); noise 20% gives 18.6% (wrong 3.5%). The dk_n setting makes no difference: 29.9% at 0% and 30.0% at 60%.

**Ablation** (each arm with its own gate on the same 4,000 experience wishes, point 5%):
- **Battery questions matter.** Removing them costs success: +8.3 [+5.0,+11.8] for full minus the no-breaker arm. Going back to SYS1-like costs +13.7 [+9.4,+18.0].
- **Not proven.** The self-check vote, 8 instead of 4 questions, name words and the trust gate have intervals that include 0.
- **Do not add.** Pool judge checks on top of the breaker lower success by 3.2.
- **Gate noise.** Refitting a gate on a different sample shifts the same arm by 4-6 points, so only gaps over about 8 points are firm.

**Honest limits.**
- **Experience size.** Only 5,484 distinct experience targets exist outside the T1/T2/T3 libraries. The "10k wishes" are those targets with 2 human-noise seeds, about 11k.
- **Experience vs T1.** Experience wishes are harder than T1 (raw accuracy 55% against 74%), so the gate is stricter than needed. That is likely why S1 missed.
- **Scope.** The battery is the same for every piece, not per piece. All inputs are strings, and the person is simulated.

**Missing knowledge.** At the 5% point, 159 of 240 T1 wishes (seed 0) say "I do not know this yet". 123 have no correct piece in memory; 36 have one, where the gate was too careful. The list is in `MISSING_KNOWLEDGE.md`.

**Next.**
1. Make experience wishes look like T1 (informative examples) and retrain the gate.
2. Use per-piece literal probes.
3. Run a real person test with plain input texts.
4. Fetch knowledge for the 123 missing wishes.

I added one line to `fork_az/MASTER.md` section 6. Nothing was left running.

Files are in `C:\Users\ilver\Desktop\AI\fork_az\guided\system2\`:
- REPORT.md
- PASS_LINES.md
- progress.md
- MISSING_KNOWLEDGE.md
- out/tables2.md
- out/tables3.md
- battery/ (inputs, per-piece outputs)
- system/ (code: engine.py, run2.py, gate.py, analyze2.py, analyze3.py)
