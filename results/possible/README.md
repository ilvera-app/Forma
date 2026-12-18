# When should Forma trust a learned world model?

**Decision on 16 December 2026** — Keep this experimental. The hybrid improved over neural prediction in several settings. It tied the simpler symbolic approach on unfamiliar planners with equal observation budgets and fell behind the program-and-tree baseline on external puzzles. No change was promoted to the editor or the permanent neural checkpoint.

[CPU demo with checkpoint](hybrid-demo.zip) · [Planner](../../discovery/possible.py) · [Verifier](../../discovery/certify.py) · [Public puzzle benchmark](arc/scores.json) · [Earlier real software study](../field/README.md)

## The most informative comparison

Each planner first saw 24 observed transitions, each with a desired-outcome and a preservation judgment. It could try four distinct first actions from an identical reset and observe their states and judgments. It then had to pick a two-action plan without seeing its final outcome. The preservation condition had to hold at both steps. No preserved first action meant withholding. All cases remain in the denominator, even impossible ones.

[Equal budgets](equal/scores.json) · [Frozen protocol](equal/protocol.json) · [Experiment code](../../discovery/equal_trial.py)

| Approach | Familiar /384 | Unfamiliar /384 | Unfamiliar guard failures | Unfamiliar withheld | Median ms |
|---|---:|---:|---:|---:|---:|
| Closest observation | 115 | 110 | 120 | 71 | 0.65 |
| Neural | 224 | 186 | 65 | 63 | 19.33 |
| Symbolic | 282 | 219 | 56 | 61 | 54.24 |
| Hybrid | 290 | 219 | 48 | 62 | 73.21 |

332 unfamiliar cases had a solution. The hybrid beat neural by 8.59 percentage points (paired 95% bootstrap interval +3.91 to +13.28). The difference from symbolic was zero (−4.69 to +4.95). Each solved 43 cases missed by the other. An observer allowed to see the answers could have picked 262 winners. That number is diagnostic only. The guard count is descriptive. Eight fewer violations does not establish a reliable safety advantage.

Times include planning and the four local probes, measured on this machine with five competing workers, one thread per worker and randomized arm order. They exclude loading the model and grading. These timings describe this implementation. The symbolic and hybrid paths also calculate diagnostic quantities.

## Can Forma learn which planner to use?

[Selection study](route/scores.json) · [Frozen decision criterion](route/protocol.json) · [Source](../../discovery/route_trial.py)

A ridge regression learned the difference in reward between the two planners on 768 separate familiar cases. Each training label used both outcomes, with a 0.25 penalty for violating the guard. Before any probe, the selector saw summaries of input dependence, ambiguity, initial forecasts and disagreements. The evaluator logged both planners for comparison. Only the chosen branch supplied the final answer. Computing both sets of forecasts costs extra time.

On 384 new unfamiliar cases, the learned choice solved **223**, the hybrid 220 and symbolic 225. Guard violations were 55, 61 and 58 respectively. The selector's advantage over symbolic was −0.52 points (−4.43 to +2.87). On 384 familiar cases the scores were 292, 293 and 286. The selector failed its criterion. Complementary wins alone do not tell the model when to switch.

## How the combination works

The input vocabulary consists of eight signed state bits and four signed action bits. The two judgments are also signed bits. There are 16 actions and 256 two-step plans. This is a fixed interface supplied by the experimenter. A frozen [13,004-parameter network](../neural_core/README.md) estimates roles, effects and goals. It operates on numbers without text.

For each output bit, observations with different labels impose a constraint. A proposed subset of inputs must include at least one coordinate on which those observations differ. The solver searches subsets of up to six inputs, falling back to the full input if necessary. It samples short consistent subsets with a learned relevance prior. Each sampled rule always returns the observed answer on known cells. At unseen cells it uses a distance-weighted estimate and a repeatable random draw. A world holds its rule tables fixed across actions.

The hybrid ranks each plan by 65% of the fraction of 64 sampled worlds that satisfy both requirements and 35% of the neural estimate. After probing it adds a 0.12 weight on predicted preservation when ranking the remaining moves. These are engineering choices. The worlds are sampled from a restricted, factorized family. Their vote is a score, with no general calibration guarantee. The pure symbolic path uses the short-rule prior without learned relevance.

## What changed when Forma could ask for evidence?

[Without probes](test.json) · [Four-probe experiment](experiments/scores.json)

| Without probes | Neural | Symbolic | Hybrid | Feasible |
|---|---:|---:|---:|---:|
| Familiar /576 | 234 | 368 | 370 | 481 |
| Unfamiliar /576 | 180 | 192 | 198 | 502 |

Parity accounts for 118 of the 136 additional familiar successes over neural. Keeping the same world across steps scored 197 unfamiliar successes versus 191 after shuffling the linkage. The paired interval includes zero. A random-table control produced 21 hybrid successes in 192 cases.

A second trial on fresh cases compared strategies within the same 384 unfamiliar problems. The hybrid went from 127 successes without observations to 221 with random probes, 232 with its four highest ranked starts and 233 with disagreement sampling. Ranking versus random gained 2.86 points (−2.34 to +8.07). Access to evidence explains most of the gain. Ranked probing still violated the guard 50 times. Even among 119 plans above the confidence thresholds, ten failed.

Familiar families are local conditional rules, cascades and parity. Unfamiliar families are a wrapping register, coupled outputs and a queue. Their layouts and objectives vary. They still share the interface, simulator conventions and evaluator design. The paired intervals resample cases within the tested mix. They do not measure uncertainty across every possible family or correct for many comparisons.

## When is a plan forced by the evidence?

[Results over 480 fresh cases](proof/scores.json) · [Verification code](../../discovery/certify.py)

For each bit the verifier considers every allowed input subset consistent with all observations. It declares an output forced only when all such subsets map the query to observed cells with the same answer. Any missing cell could take either value. Checking masks of exactly the allowed width also covers smaller functions because they can ignore extra coordinates. The verifier then enumerates every possible endpoint and requires both judgments to be forced positive at each one. The first step must already have been observed to preserve the guard.

* With unrestricted deterministic functions of the visible bits, 67 plans across **27 of 480 cases** were certified. All 67 passed independent execution. In 308 cases there was at least one working continuation among the probed starts. Most working continuations could not be established from the available evidence.
* In the two families guaranteed by construction to have at most three inputs per output bit, restricting the proof to that class increased coverage from 13 to **64 of 192 cases**. All 1,099 certified plans passed. This comparison uses external knowledge about the environment. The demonstration defaults to unrestricted dependencies.
* The guarantee assumes stable deterministic transitions, full state, truthful judgments, exact reset and a valid support limit. A plausible rule that fits every observation can still be false. Hidden state or incorrect feedback can invalidate a certificate. No claim about arbitrary software follows.

[Tests](../../discovery/test_possible.py) check the forced-bit calculation against all 256 Boolean functions on three inputs for 32 labelings of five observed inputs at each of three bounds. They also check contradictory evidence, repeatability, the four-query budget and execution of certified examples.

## Does learning persist?

Two student updates were saved as research candidates. Both failed their predeclared promotion checks.

1. [Outcome-based student](promotion.json) learned from one executed plan per training case across 1,344 cases. It scored 370 versus 376 for its teacher on the [576-case promotion set](gate.json). It later got 216 versus 198 on unfamiliar cases. Using those later scores to reverse the decision would turn evaluation into training.
2. [Reusable rule library](library/promotion.json) mined ten recurring families of small Boolean functions after normalizing permutations and inversions. At 18 examples per case it scored 292/672 on the [gate](library/gate.json) versus 263 unchanged and 286 with a uniform prior over small rules. Its advantage over the uniform prior was uncertain. On a [fresh test](library/test.json) the counts were 458, 398 and 435 out of 1,056. The unfamiliar portion was 141 versus 139 for the uniform prior. The learned library remains disabled.

## External transfer

The public [ARC-AGI-1 evaluation](https://github.com/fchollet/ARC-AGI) supplied 400 tasks and 419 query inputs. One prediction per input was allowed. A task required every shape and cell correct for every query. A separate command read the saved answer labels only after predictions were hashed. No extra gradient training used those answers. This was a local evaluation on a public dataset. It has no private-test certification.

The grid adapter supplies spatial features, shape proposals, object measurements, a program search and a per-task ExtraTrees classifier. The same frozen neural predictor operates on selected binary measurements. The two-step simulator is absent here. These are substantial supplied capabilities.

| Approach | Exact tasks /400 |
|---|---:|
| Copy | 0 |
| Neural through grid adapter | 8 |
| Tree classifier | 19 |
| Exact program with tree fallback | 31 |
| Exact program with tree and neural fallback | 29 |

The hybrid gained one task and lost three against the strongest comparator. Exact programs fit all demonstrations on 15 tasks and generalized on 14. In 60 tasks no supported shape or exact program was available. The grid result gives no evidence that the extra neural component improves broad reasoning.

## Reproduce

Extract the [demo](hybrid-demo.zip) and run from its root using Python 3.12 with NumPy and CPU PyTorch. Tested locally with NumPy 2.5.5 and PyTorch 2.15.0+cpu.

~~~text
python -B -m discovery.possible_demo --seed 0
python -B -m discovery.possible_demo --seed 0 --bound 3
python -B -m discovery.possible_demo --seed 101
python -B -m unittest discovery.test_possible
~~~

Seed 0 illustrates a correct hypothesis that only receives a certificate under the tighter valid bound. Seed 101 illustrates withholding. The demo never edits a repository. The following commands regrade the saved ledgers from the full Forma working directory.

~~~text
python -B -c "from discovery.possible_trial import grade; grade('gate'); grade('test')"
python -B -c "from discovery.orbit_trial import evaluate; evaluate('gate'); evaluate('test')"
python -B -m discovery.check_plans grade
python -B -m discovery.equal_trial grade
python -B -m discovery.route_trial grade
python -B -m discovery.proof_trial grade
python -B -m discovery.grid_trial grade
~~~

Hashes detect changes to the recorded artifacts. These are local experiments with shared code and accessible seeds. Earlier simulator trials derived planner randomness from case seeds. The equal-budget and routing trials generate independent planner and environment seeds. The planner uses no simulator seed to reconstruct rules. A third party has not audited isolation.

## Release decision

The prior [historical study](../field/README.md) validated zero repairs across 181 reports. This investigation did not rerun or improve that result. The next software test should require extracting state, possible interventions, intended changes and preservation checks from a new repository, with no supplied bit interface or developer fix. Measure separately whether the representation predicts unseen effects, which observation changes the plan, and whether the patch passes independently held-out checks. Compare to the simpler planner at the same time and execution budget. Keep the editor unchanged until that evidence exists.
