# Forma · Verified planning and temporal learning

16 December 2026 · [Replay all 960 attempts](replay.html) · [Earlier decision model](../induction-v1/README.md)

**Decision** Keep the previous shared decision model. Use the learned planner and relational predictor as opt-in research components. The planner discovers routes through probes. The predictor learns dynamics from examples. Neither has demonstrated autonomous repository repair. They share an evidence journal, but the relational forecast is still a separate readout. It did not drive the reported planning gains.

## What the 79.61% measured

The original 1,280 tasks each give 32 examples, eight candidate actions and an implicit objective with a preservation constraint. Inputs have 12 binary channels. Each choice predicts eight effect bits. Exactly one choice succeeds. Uniform random choice averages 12.5%. The earlier hybrid got 1,019 choices right and also predicted the entire chosen effect correctly on 935. It violated the preservation constraint 163 times. It got 256/256 in arithmetic and spatial tasks, 243 in program, 212 in intervention and 52 in sequence. Only six sequence choices had both a correct decision and exact effect. These problems supply the options, and contain no issue text, code editing loop or long plan.

| Fixed protocol | Previous | Single-step blend | Multi-step blend | Correct choice and effect, multi-step |
|---|---:|---:|---:|---:|
| [Original](shared/v1.json) | 1019/1280 | 1026 | 1023 | 938 |
| [New draws](shared/fresh.json) | 1011/1280 | 1009 | 1009 | 938 |
| [Alternate mechanisms](shared/alternate.json) | 819/1280 | 815 | 814 | 652 |
| [NumPy operations](shared/software.json) | 309/573 | 326 | 328 | 254 |

New draws use different seeds from earlier reports. The software generator excluded three shift cases before scoring. The NumPy improvement was 3.32 percentage points with a paired bootstrap interval of 1.75 to 5.06. It did not establish superiority over one-step training. The original sequence score moved from 52 to 54/256, with seven correct choices plus effects. Fresh sequence stayed at 47/256. The [predeclared gate](shared/design.json) failed. These paired tests share generators with prior work. They are internal evaluations, with no external auditor.

## Learning to plan

A solver receives four command identifiers, 32 current transitions, a start and a goal among 256 states. It may make 192 distinct simulator probes from states reached through confirmed actions. This assumes cheap reset or branching from a verified state. Each probe costs one, regardless of prefix length. The judge independently verifies reachability, probe limits, every returned step and final state. A failed search counts as a failure even if it abstains. Optimal lengths are used only by the evaluator.

The [first experiment](routes/scores.json) solved 542/960. Storing route fragments of 2 to 64 steps gave exactly the same successes as flat memory. Do not claim learned hierarchical decomposition. The [second experiment](transfer/scores.json) used fresh worlds and a learned search order. A neural value model trained on fully explored practice graphs estimates promising actions. A separate eight-weight priority function learns from the success and cost of search on other practice worlds. Features include depth, confidence from the action scorer, known connectivity, whether a state was visited and distance through remembered edges. The search algorithm, feature set, verifier and training objective are human-designed. No hidden target path, true distance or family label is passed to the solver.

| Same 960 goals | All | At least 64 steps | At least 100 steps |
|---|---:|---:|---:|
| Queue control | 293 | 0 | 0 |
| Earlier planner | 543 | 84 | 22 |
| Before priority training | 406 | 0 | 0 |
| Round 1 | 524 | 18 | 0 |
| Round 4 | **710** | **230** | **92** |
| Total | 960 | 336 | 192 |

Each of 96 worlds has ten goals. A new process reloads memory at the midpoint and the simulator permutes controls at 64 states. Earlier edges remain hypotheses. Every committed step requires current evidence. Round four reached 340/480 goals before the change and 370/480 after. The second half includes different goals and greater experience. Of 261 episodes with a contradicted probe, 153 ended in a verified solution. The judge found no invalid returned plan across 710 successes comprising 38,211 steps. The other 250 attempts failed. The gain over the earlier planner was 17.4 percentage points, paired 95% bootstrap interval 14.4 to 20.3 resampling whole worlds. Round four lost on short tasks versus round one, 248 vs 278 out of 369. The largest successes come from narrow corridors.

### Extra transfer audit

[Separate audit](audit/scores.json) with 128 fresh worlds. The same final weights were used for cold, frozen and updating memory. The depth and breadth controls order by depth with a small bonus for free examples. No-value removes the neural action estimate while retaining the other learned weights.

| Goals | Depth | Breadth | Cold | Frozen after one goal | No value | Updating |
|---|---:|---:|---:|---:|---:|---:|
| Familiar layouts / 640 | 352 | 193 | 363 | 397 | 453 | 451 |
| New layouts / 640 | 126 | 5 | 120 | 181 | 203 | 237 |

On trees the final system solved 35/160, mazes 44, cycles 66 and portals 92. New layouts expose poor transfer. Frozen memory can be harmful when the world changes. On familiar layouts, removing the neural action estimate had almost no effect.

## Predicting the future

[Neural training](training.json) used 25,600 practice worlds and matched one-step and unrolled losses. The gate kept round one, rejecting all three subsequent proposals. On the [original rollouts](roll/original.json) the retained neural model predicted 7/3072 entire 128-step paths correctly, versus 293 for the previous model. Final-state accuracy alone concealed errors. The retained model got 492 endpoints right. Refresh controls receive privileged feedback, and the periodic control refreshes immediately before the final prediction.

[Persistent evidence experiment](lifetime/fresh.json) stores independent observations, reloads in a new process and averages possible shared context trees with simple Boolean functions. The 96 new worlds each have 64 trajectories. Predictions are sealed before grading and run without corrections. Each world receives additional demonstrations between rounds. This is within-world learning. Exact initial test inputs are excluded from support. Later steps may revisit known transitions.

| Observations per world | Entire 512-step paths / 6144 | Exact unseen transitions / 184451 |
|---|---:|---:|
| 32 | 0 | 77102 |
| 96 | 1609 | 146922 |
| 256 | 4992 | 176389 |
| 32 plus exact lookup of later observations | 0 | 77102 |

The lookup control gets perfect answers for all known transitions. Its failure shows that recall alone was insufficient. [Matched 256-example controls](matched/scores.json) on fresh cases compared random observations and a balanced orthogonal design. On the six familiar families with random sampling the tree mixture solved 3737/4608 paths, per-command linear regression 1853 and Extra Trees 15. On three extra families it solved only 128/2304.

[Final relational test](relations/scores.json) used new seeds after the prior failures were observed. The additional mechanism searches for small input subsets with a consistently determined output, repeated coverage and agreement among equally small candidates. It learns the relevant variables and truth tables. The binary vocabulary and minimum-support bias are designed. The search cost grows combinatorially.

| 512-step paths | Prior, 256 | Relational, 256 | Relational, 32 |
|---|---:|---:|---:|
| Six familiar families / 4608 | 3840 | 3840 | 1 |
| Five extra families / 3840 | 64 | 2304 | 0 |
| All / 8448 | 3904 | 6144 | 1 |

The relational model solved all runs of bytes, deque, set, pipeline, propagation, multiplex, triples and random four-input functions. It solved zero arithmetic register, threshold or random six-input paths. At 256 examples the coverage rule cannot admit a full six-input table. It got 206588/253445 unseen one-step transitions right. The 8448 trajectories share only 132 worlds. Repeated deterministic states and cycles make 512 steps easier than 512 independent decisions. This result cannot replace the original benchmark. There the temporal problem hides the sequence structure in a flattened input.

## Persistence and reproduction

[Runtime](../../discovery/process_runtime.py) exposes Persistent(root, world, commands). Use a separate world ID per environment, four distinct command codes from 0 to 15 and one writer per journal. The solve method accepts a start, goal, 32 current (state, action index, destination) examples and a deterministic probe callback. The result contains a verified path or null, probes and conflicts. The forecast method fits a relational readout over the latest stored edges. The journal records failures as well as solutions. Hash chaining detects damaged records, without protecting against deliberate replacement or tail deletion. The research runtime leaves existing defaults unchanged.

The [frontier practice loop](../../discovery/frontier_fit.py) uses 16 practice worlds for selection, 32 separate validation worlds per round, and persists the best candidate. It accepted rounds one and four. The [action estimator](path-training.json) accepted four rounds. No evaluation reward updates weights. There is no unattended self-training service. These are bounded selection and memory loops.

From the Forma directory, the following commands recheck the archived runs with the existing environment. Training archives are immutable. Use a separate output namespace for new experiments.

~~~powershell
python -B -m unittest discovery.test_process discovery.test_inductive discovery.test_partial_order
python -B -m evaluation.process_decisions grade
python -B -m evaluation.journeys grade
python -B -m evaluation.transfer_routes grade
python -B -m evaluation.route_audit grade
python -B -m evaluation.lifetime grade
python -B -m evaluation.process_replay
~~~

The viewer opens the longest verified recovery. World 47, episode 9 required 152 steps and used 177 probes. The tests replayed all 40 episodes from one world per original layout, reopening the journal after each goal. They also checked invalid probes, corruption and stale edges.

**Next gate** Freeze the planner and compare updating vs frozen experience on real multi-step software changes where probes consume actual execution time. Measure final hidden test success, regression rate and cost. Keep the 32-example and shifted-world tests as separate guardrails. No new repository repair score is claimed.
