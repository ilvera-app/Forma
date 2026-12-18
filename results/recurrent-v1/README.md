# Forma · What can we learn from transitions?

16 December 2026 · [Offline scorecard](scorecard.html) · [CPU demo](forma-experience.zip) · [Previous study](../relations/SHARED.md) · [Audit](audit.json)

**Decision** — Keep the previous 42.50% system intact. The conservative order-search variant is a useful experimental comparator at 57.66%. The adaptive variant reached 56.64%. Neither qualifies as general self-improvement. The target of more than 75% requires at least 961 correct decisions in 1,280 cases. Even fixing every sequence error would leave the adaptive model 19 cases short.

## Results on the unchanged test

Every model receives 32 demonstrations of anonymous 12-bit inputs, 8-bit effects and two judgments. It must choose the only acceptable input among eight new candidates. Candidate effects, judgments, task names, timestamps and the generator are unavailable to the predictor. The same pipeline runs every case. The primary metric remains action accuracy. Chance is 12.5%.

| Cases correct /256 | Previous | Initial recurrent | Conservative order search | Final adaptive |
|---|---:|---:|---:|---:|
| Python list transformations | 119 | 164 | 152 | 154 |
| Arithmetic | 157 | 161 | 157 | 157 |
| Spatial | 95 | 256 | 256 | 256 |
| Sequence | 53 | 52 | 53 | 39 |
| Intervention | 120 | 119 | 120 | 119 |
| **Total /1,280** | **544** | **752** | **738** | **725** |
| **Accuracy** | **42.50%** | **58.75%** | **57.66%** | **56.64%** |
| Correct choice and exact effect | 278 | 546 | 543 | 542 |
| Constraint violations | 458 | 341 | 338 | 356 |

[Initial recurrent results](benchmark/v1.json) · [Conservative results](confirm/v1.json) · [Final evaluation](final/v1.json)

The adaptive variant gained 181 correct choices over the previous model. Spatial alone contributed 161 of those. Removing spatial leaves 469/1,024 versus 449/1,024. The original sequence test hides time by permuting all inputs. It provides no intermediate states. A procedure that learns from ordered state transitions is solving an easier identification problem than one that must discover time order from the last state alone.

## Robustness after development

The first recurrent model fell from 163 to 115 correct list-transformation cases against its paired baseline on alternate rules. A partial explanation had fit one slice of the data and extrapolated poorly. We added a replay check that requires the remaining observations to admit a consistent mapping from the recovered variables. Agreement on observations can still be accidental.

The following table compares all arms on the same final draws. The original cases and software check were reused. Fresh and alternate rows are independent seeds generated after freezing the final system. Mechanism families were already known.

| Suite | Previous | Conservative | First adaptive checkpoint | Fixed equal blend | Final adaptive |
|---|---:|---:|---:|---:|---:|
| [Original](final/v1.json) /1,280 | 544 | 738 | 727 | 732 | 725 |
| [Fresh](final/fresh.json) /1,280 | 537 | 731 | 742 | 742 | 737 |
| [Alternate mechanics and goals](final/alternate.json) /1,280 | 428 | 598 | 591 | 593 | 594 |
| [Numerical software behavior](final/software.json) /575 | 324 | 324 | 322 | 324 | 324 |

Final adaptive accuracy was 57.58% on fresh cases and 46.41% on alternate mechanisms. The gains over the previous model had paired case-bootstrap 95% intervals of +13.28 to +17.97 and +10.63 to +15.39 percentage points. Neither suite established a reliable advantage over the conservative model. The final adaptive model regressed in at least one domain in each suite. Fixed weighting tied conservative order search on both of its own fresh suites. One of 576 NumPy trials, a right-shift case, lacked enough variation for the owner to construct a valid question. No solver-specific errors were excluded.

## How much intelligence did we supply?

* **Temporal inference.** [The search](../../discovery/order_search.py) tests whether some subset of inputs preserves the sum of effect channels. It tries to undo unknown, conditional channel permutations recursively. For a proposed last operation, it checks whether distances agree when conditioning on the other inputs. A surviving path must reproduce all observed outcomes in that slice. [The challenger](../../discovery/recurrent_verify.py) checks for smaller conserved subsets and learned mappings on the residual slice. The order and transformations are inferred from examples. Conservation, permutation search, depth limits and the replay rule are engineered. This family happens to suit the spatial test very well.
* **Learned reasoning.** A [shared recurrent cell](../../discovery/recurrent_map.py) exchanges conditional evidence between output channels. One pass and three passes both solved 752 original cases. Disabling the ordered proposals reduced this to 555. Disabling the learned links yielded 753. The large improvement comes chiefly from structural search.
* **Representation and memory.** [Transition memory](../../discovery/transition_memory.py) scores partitions of anonymous inputs according to how well a shared context compresses channel behavior. It averages up to 16 plausible partitions. The hypothesis family includes signed copies, constants and an error model. A [small neural estimator](../../discovery/transition_train.py) learns when to trust the memory. The adaptive system uses this estimator when a replay-supported path is absent. No per-domain solver is selected.
* **Bounded imagination.** [The alternative estimator](../../discovery/recurrent_runtime.py) eliminates constrained coordinates and uses at most 32 complete states per action instead of 256. On the first recurrent trial it reached 737/1,280 versus 752/1,280. The 32-state result belongs to that trial. The final headline scores use dense integration. The current representation is still eight bits wide. Subset searches and the permutation lookup remain costly.
* **Computational cost.** [One-thread CPU timing](latency.json) over 50 cases after five warmups measured median 11.39 ms for the previous model, 56.46 ms for the adaptive model and 57.89 ms for its bounded alternative. Reducing the number of integrated states did not speed up the complete pipeline.

## Did continued learning work?

[Recurrent training](training.json) · [Memory training](experience/training.json) · [Implementation](../../discovery/recurrent_practice.py)

The first loop generated 3,072 practice worlds over four rounds, selected eight of sixteen future observations per world, and retained earlier verified experience. A separate set of 256 worlds per round gated updates. It required lower effect log loss and no reduction in completely correct states. Round two reduced loss but lost one exact outcome, so its weights were rolled back. Rounds one, three and four passed. On the original 1,280 cases, active selection scored 752, random selection 749, and restarting each round 755. On the first alternate draw active selection lost to random, 567 to 580. This does not justify a general active-learning advantage.

The second loop used 1,536 separate practice worlds and 512 validation worlds. It learned from future executed outcomes, with training and validation separated from the decision benchmark. Round three failed its loss check. The round two and round three weight hashes are identical. These are automated updates and rollbacks inside a bounded training run. They do not establish recursive improvement or guarantee that passing the practice gate improves decisions on a new distribution. No benchmark answers were used as training targets.

Practice includes random switching, rearrangements, Boolean circuits, recurrent machines, shared conditional maps and noise. These priors overlap the kinds of structure found in the evaluation. The learner has no access to the evaluation implementations. The owner and learner run in the same workspace. This is a local audit rather than an externally administered blind evaluation.

## Separate temporal test

[Owner and rollout code](../../evaluation/experience_time.py) · [Full results](final_time/scores.json) · [Paired uncertainty](final_time/paired.json)

The system saw input-state, event and next-state triples from 96 simulated worlds. Each used a deque, byte array, set or byte register, with hidden wiring. The state was exposed as eight bits. Future events were known, but after the first step the learner had to feed back its own predicted state. The first query was disjoint from observation inputs. Later transitions could revisit prior observations. Each horizon has 3,072 trajectories. A success means the entire state matches at that horizon, even if an earlier prediction was incorrect.

| Horizon | Previous with 32 | Adaptive with 32 | Previous with 128 | Adaptive with 128 |
|---|---:|---:|---:|---:|
| 1 | 742 | 1,055 | 1,525 | 2,339 |
| 2 | 353 | 589 | 951 | 1,898 |
| 4 | 178 | 293 | 522 | 1,411 |
| 8 | 107 | 155 | 317 | 1,084 |

At eight steps with 128 observations the final model reached 35.29%, compared with 10.32% for the previous model, 32.49% for the first checkpoint and 32.98% for fixed weighting. The final checkpoint gained 2.80 percentage points over the first checkpoint (paired 95% interval +1.63 to +4.07, resampling worlds). With 32 observations the corresponding gain was 0.20 points (−0.20 to +0.62). These are exploratory comparisons. The additional observations and explicit time structure are not available on the main test.

## Transfer to project histories

[History experiment](../../evaluation/experience_history.py) · [Per-repository results](final_history/scores.json) · [Initial memory controls](history/scores.json)

The history owner used 25 local repositories and first-parent Python change histories at pinned heads. The first third of each history selected up to 12 frequent Python files, with the first eight eligible as companion targets. Given one changed file selected by a commit-hash index, the learner forecast another file touched in the same commit using the last 32 observations. The owner scored only commits with an eligible hidden companion. Of 2,985 predictions, 832 were eligible across 18 projects. The seven other projects had no scored examples. This is a retrospective ranking test on a restricted vocabulary. It does not measure arbitrary change impact or repairs.

| Method | Hits /832 | Equal-weight mean across 18 projects |
|---|---:|---:|
| Previous, recent memory | 533 | 64.36% |
| Adaptive, recent memory | 536 | 64.55% |
| First adaptive checkpoint | 536 | 64.14% |
| Historical co-change frequency | 550 | 66.55% |

No evidence supports replacing the simple co-change baseline. The [historical repair study](../field/README.md) remains at zero independently verified repairs across 181 reports. No editor or repository was modified by these tests.

## Reproduce

Extract the [CPU demonstration](forma-experience.zip) in a new directory with Python 3.12, NumPy, SciPy and CPU PyTorch installed. The archive includes weights and examples for inference.

~~~text
python -B -m discovery.order_demo example.json
python -B -m discovery.experience_mind example.json
python -B -m discovery.experience_mind example.json --bounded
python -B -m discovery.rollout_demo stream.json
python -B -m unittest discovery.test_experience
~~~

The first run encountered an empty query slice in a residual calculation. We fixed the empty-slice case before scoring and kept the [same seeds](benchmark/revision.json). A later [serialization fix](final/corrected.json) paired predictions with their support flags before locking any scores. Both original protocols are preserved. The audit reconstructed case scores and verified disjoint demonstration and candidate inputs within each case, checkpoint integrity and rollbacks. Repeated original cases and software cases across studies are not independent replications.

From the full checkout, use the commands below to check stored outputs without starting training.

~~~text
python -B -m evaluation.experience_audit
python -B -m evaluation.recurrent_trial grade
python -B -m evaluation.recurrent_confirm grade
python -B -m evaluation.experience_trial grade
python -B -m evaluation.experience_time grade
python -B -m evaluation.experience_history grade
python -B -m unittest discovery.test_experience discovery.test_relations
~~~

**Next decision** — The release score must still use the same observation budget. Before scaling training, compare ordered transition observations against terminal-only observations with equal information and compute budgets. A promotion gate should include independent action choice, sequence retention and software results alongside effect loss. Keep those decision tests separate from practice validation.
