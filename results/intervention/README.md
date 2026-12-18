# Can Forma learn consequences before learning words?

This is a research branch. The editor and default patch policy are unchanged. The two experiments share a requirement that a prediction be testable by execution. They currently use different representations. No learned connection between an English question and the simulator has been demonstrated.

## First ask what an action does

Each task hides one function behind eight binary controls. Each control changes one part of a supplied string. The learner sees the control settings and returned strings. It starts with the unmodified input and each individual change. It then chooses 15 further calls by estimating where rival explanations disagree or a local rule still has a missing entry.

The learner aligns returned strings, groups positions that vary together, finds small sets of controls sufficient to distinguish observed changes and assembles local conditional tables. It can replace the original coordinates with combinations of binary controls. When a prediction fails, it rebuilds its explanation from the evidence. To work backwards it looks for the fewest active controls whose predicted result equals the requested output. This last lookup enumerates 256 settings. It will need a different planner to scale.

The execution owner reserved 64 configurations in each task and locked all predictions before scoring. Training for the interaction prior used 128 tasks on eight separate APIs. Testing used 128 tasks on eight other Python operations and 24 on Markdown and sqlparse. The carrier phrases recur. These are controlled interventions on real functions with supplied controls. The 152 underlying tasks repeat across three interfaces.

| Interface | Exact on held-out settings | All 256 correct | Reached target never observed during exploration |
|---|---:|---:|---:|
| Ordinary | 8,327 / 9,728 | 108 / 152 | 1,525 / 1,789 |
| Controls mixed by XOR | 6,358 / 9,728 | 76 / 152 | 1,096 / 1,786 |
| Conditional combinations | 4,106 / 9,728 | 5 / 152 | 640 / 1,785 |

On ordinary interfaces, 8,132 of 9,525 hidden cases whose answer string was new were exactly right. Of 1,824 inverse goals, including previously seen outputs, 1,559 succeeded and 1,551 used the globally fewest edits. There were 20 wrong proposals and 245 unanswered goals. The 12 goals per task came from held-out inputs, so they were feasible by construction. The all-256 measure includes paid calls. These cases are correlated within each underlying function.

## Which part earned its place?

| Method | Ordinary | XOR | Conditional |
|---|---:|---:|---:|
| Local model with active queries and learned prior | 85.6% | 65.4% | 42.2% |
| Active from scratch | 85.6% | 64.6% | 42.1% |
| Same model with random extra calls | 80.4% | 63.9% | 35.1% |
| Original coordinates on the exact same calls | 85.6% | 8.0% | 42.4% |
| Ridge on the exact same calls | 81.1% | 1.4% | 19.9% |

The strongest effect comes from discovering useful combinations when the interface matches the supplied parity hypothesis family. Forma was given that family, along with output alignment, a query strategy and the local rule format. It learned the particular axes and rule contents. The same calls on conditional combinations slightly favor keeping the original coordinates. The prior gained only four correct ordinary predictions over starting from scratch. On the two project APIs it lost 27. There is no strong evidence for cumulative intelligence here.

A separate replay check regenerated all 456 small Python programs, checked every prediction against the frozen records and verified retention of all paid observations. [One successful example](direct_simulator.py) predicts Markdown results for one set of eight edits. For target 174 it had never tried that combination or seen the answer. [The replay record](replay.json) includes the actual input, exact target, previous surprise and paid queries. Examples were selected after scoring for illustration.

## Does surprise find a real issue?

The [fresh issue trial](fresh/scores.json) excluded previously evaluated issue identifiers. The probe received stripped title words and pre-change project tests. It selected a string argument, made new edits, predicted outcomes before observation and nominated one discrepancy. The evaluator required repeated correct behavior on the developer revision, repeated discrepant behavior before it, an unchanged control case and coverage of the affected path.

Across 160 historical cases, 145 yielded no runnable action in the restricted environment. Action extraction, allowed types, dependencies and old Python versions limit this stage. Two runnable cases produced no surprise. Thirteen produced surprises and zero met the criterion. The model predicted 186 of 225 observations correctly. This is a failure of the end-to-end attempt. It says little about the other 145 cases individually. Predictability alone gives no authority to decide which behavior should change.

## Next decision

Keep the executable model as a research component. Give it a new challenge where it must discover controls from project traces and distinguish several explanations that agree on all initial examples. Require an independent specification or invariant for which outcome is desirable. Hold out whole projects, report runnable coverage separately and compare against scratch at equal execution cost. A win requires more independently confirmed behaviors, including on projects outside the learned family.

[Reverse English experiment](language/README.md) · [Trial specification](before.json) · [Scores by task](performance.json) · [Prediction hashes](trial-lock.json)

From Forma, run **python -B -m discovery.replay** to audit the saved models. The execution owner is in [review.py](../../discovery/review.py), the learner in [latent.py](../../discovery/latent.py) and the project trial in [hunt.py](../../discovery/hunt.py). These checks use the local state directory.
