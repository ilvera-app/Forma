# Endpoint-only neural learning

**Conclusion.** Forma can learn some hidden transitions by fitting whole episodes. The result requires repeated experience of the same process, observable starting states and known action order. It does not demonstrate discovery of an arbitrary causal mechanism from an isolated result. The general V1 plateau remains.

## What information was allowed?

Each example contains a signed six-bit starting state, three to six ordered actions of four bits each, and a single six-bit final state. The training loss is the binary logistic loss at the end of the sequence. No hidden target, single-step demonstration, reference transition implementation or answer to an intervention goes into the network. Gradients propagate through its own internal state. Forecasting uses repeated neural updates. There is no search over programs, simulated candidate solutions or latent paths.

The [owner](../../evaluation/terminal_owner.py) generates the examples and later tests. Twelve simulated systems include queues, storage, circuits, a reservoir and order processing. A different permutation and polarity of state and action bits hides their names in each context. A separate set of weights is fit per context. The same training procedure is used throughout. The number of state variables, alignment of initial and final coordinates, and a time-invariant update are supplied architectural assumptions. The model has no direct access to a clock, task label or simulator. These are endpoint tests of individual learned systems. They do not measure zero-shot transfer between systems.

## Results

The [initial run](scores.json) trained three networks on 48 contexts. At step 12 the unrestricted 32-unit hidden model scored 83.41%, the six-unit recurrent model 86.05% and a version with multiplicative gates 90.78%. On the [separate prefix audit](path-scores.json) the unrestricted model was correct at the end 83.72% of the time but got every step right only 51.87%. The corresponding figures for the gated model were 90.61% and 88.38%.

The [next model](../../discovery/latent_transition.py) retains a signed continuous coordinate for each measured state variable. It augments the transition input with the products of every pair of coordinates, learns their coefficients, and adds a small nonlinear network and a learned memory coefficient. This gives it a direct way to express interacting causes. No weight specifies which variable should affect which other variable. After seeing the first experiment's weak circuit and rotation results, I chose this design and refit both models from scratch on 72 new contexts of the same 12 families.

[Replication results](lifted/scores.json) use 4,096 training episodes per context and 256 paired queries per context per horizon. One event bit changes in each pair. The primary metric requires all six final bits to match exactly.

| Test | Gated model | Pairwise model |
|---|---:|---:|
| One step, never trained at this length | 89.12% | 94.82% |
| 12 steps | 88.89% | 95.68% |
| 24 steps | 88.94% | 95.61% |
| Both outcomes correct when the change mattered, 12 steps | 69.78% | 86.38% |
| Same measure at 24 steps | 59.36% | 81.44% |
| All 12 states correct on 9,216 additional sequences | 87.16% | 94.06% |

For the [trajectory audit](lifted/audit.json), the frozen networks received every prefix separately. Predictions were locked before comparison with the hidden states. The auditor can see the internal simulator history, the fitted predictor cannot. This checks predictions of intermediate outcomes, not uniqueness of a learned explanation. Correct endpoints alone can hide compensating errors and many interventions have no effect.

The 12-step gain was 6.78 percentage points. Bootstrapping contexts within these families gives a 95% interval of +1.49 to +11.68 points. Resampling the 12 families instead gives −0.04 to +16.95 points. Most of the gain comes from circuits (13.2% to 64.2%) and rotations (53.9% to 84.6%). Reservoir accuracy declined slightly (99.7% to 99.4%). The predeclared requirement of no family loss therefore failed.

## Data requirements

The [data-size study](curve/scores.json) used 24 additional contexts, matched initial parameters, nested data subsets and 1,600 updates per model. The same 128 held-out sequences per context were used at every training size. Totals count sampled episodes. Repeated inputs are possible in training. Test lengths differ from training lengths.

| Training episodes per system | One-step state | 12-step final state | All 12 states |
|---:|---:|---:|---:|
| 32 | 11.30% | 15.33% | 0.03% |
| 128 | 38.18% | 45.15% | 14.23% |
| 512 | 80.63% | 83.27% | 79.30% |
| 2,048 | 87.57% | 89.06% | 86.69% |
| 4,096 | 88.90% | 89.55% | 87.34% |

The gain beyond 2,048 episodes was negligible. The separate 4,096-episode result of 95.68% came from a different panel and update budget. There is substantial variation between fits. Each system received more supervision than V1 provides. This result cannot be compared directly to the previous one-step-supervised trials with 64 examples.

[Sparse follow-up](sparse/scores.json) used 36 additional contexts and 800 updates, comparing smaller initial weights plus a penalty on unnecessary connections against the same dense architecture. It improved 12-step exact accuracy from 15.0% to 17.6% with 32 examples, from 47.3% to 61.9% with 128, and from 83.2% to 83.4% with 512. The 128-example result is useful, but the improvement depends heavily on the data budget. The penalty and initialization were changed together.

## V1

[Neural transfer](general/scores.json) uses the standard fixed 32 demonstrations with eight candidate actions. No true query effects or extra observations enter prediction. The general test does not identify a starting state or action order. It cannot directly supply the same time-series representation. Two tests address that mismatch.

- A separate [neural network](../../discovery/endpoint_net.py) learned to infer consequences from anonymous demonstrations of randomly generated routing and nonlinear circuits. The final checkpoint scored 332/1,280 on the fixed panel and 329/1,280 on a fresh draw, compared with 313 and 328 for the previous neural model. The first 500-update checkpoint got 345 on the fresh panel. Additional training gave no sustained gain. The [correction record](general/correction.json) documents a tensor broadcasting fix before the first training update. The original cases and seeds stayed fixed.
- The [architecture transfer trial](transfer/scores.json) fits new parameters from the 32 visible examples in each problem, with 80 gradient updates and no query feedback. Each input conditions three recurrent updates from a zero latent state because V1 supplies no action boundaries. The same frozen neural judgment head evaluates the predicted effects for both recurrent models. This is a test of architectural transfer, not transfer of the fitted weights from the 12 simulated systems.

| Fixed-input V1 panel | Previous neural | Gated recurrent | Pairwise recurrent |
|---|---:|---:|---:|
| Original | 313 | 265 | 250 |
| Fresh | 328 | 252 | 244 |
| Additional replication | 346 | 278 | 262 |

Each denominator is 1,280. The architectural improvement in simulations did not carry over to anonymous V1 inputs. The strongest 12-step result depends on the evidence identifying which bits describe state and which are ordered events. These comparisons do not isolate that factor from training size, distribution shift or optimization.

The sparse variant scored 270/1,280 versus 313 on the original, then 290/1,280 versus 325 on its own independent draw. The [integrity audit](integrity.json) checked four distinct V1 panels for seed overlap, confirmed every query was absent from its own demonstrations, and checked that each of the 18,432 intervention pairs per replication horizon changed exactly one event bit. It also checked that no test horizon occurred during training. These checks do not prove that the simulator families represent general real-world reasoning.

The historical [hybrid benchmark](../contrast-v1/README.md) remains 1,019/1,280 (79.61%). That solver was not used here. All new runs used neural prediction exclusively. No V2 work or deployment changes were made.

## Reuse

[ProcessModel](../../discovery/terminal_runtime.py) is an opt-in CPU API. Supply batches grouped by duration. It validates signed inputs, rejects intermediate labels and single-step training, and can export and restore weights. Use one instance per process.

~~~python
from discovery.terminal_runtime import ProcessModel
m = ProcessModel(states=6, events=4)
m.train([(start3, actions3, end3), (start4, actions4, end4)])
prediction = m.predict(new_starts, future_actions)
~~~

Inputs have shapes [episodes, states], [episodes, steps, events] and [episodes, states]. Outcomes here are binary. Ambiguous histories, partial state observability and interpreting a human's intended outcome remain outside this result. Observing what happened cannot by itself determine what someone wanted.

From Forma, reproduce grading on the sealed predictions.

~~~powershell
python -B -m evaluation.terminal_test grade
python -B -m evaluation.lifted_trial grade
python -B -m evaluation.lifted_audit
python -B -m evaluation.terminal_curve grade
python -B -m evaluation.terminal_transfer grade
python -B -m evaluation.lifted_general grade
python -B -m evaluation.terminal_sparse grade
python -B -m evaluation.terminal_integrity
python -B -m unittest discovery.test_terminal discovery.test_reviewed_process
~~~
