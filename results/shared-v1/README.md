# Forma shared-model baseline

16 December 2026 · [Protocol and checkpoint hashes](protocol.json) · [Per-case scores](baseline.json) · [Task generator](../../evaluation/shared_world.py) · [Scorer](../../evaluation/shared_score.py)

**24.45% action accuracy.** The current joint-2200 checkpoint selected the one action meeting both requirements in 313 of 1,280 fresh generated cases. Chance is 12.5%. On 55 cases (4.30%) it also predicted every bit of its chosen action's outcome correctly. These percentages measure two tasks on a fixed interface. They cannot be interpreted as a fraction of general intelligence achieved.

## One checkpoint, one decision rule

Each case gives the same frozen 13,004-parameter model 32 demonstrations of a 12-bit input, its eight-bit effect and two judgments. It sees eight new inputs and chooses one. Each set contains exactly one acceptable choice and seven failures in random order. The model sees no family tag, hidden rule, candidate outcome or test judgment. It starts with a fresh context for each case. Its fixed policy maximizes the product of two predicted probabilities. Every domain counts equally.

The owner permutes the input and effect coordinates. It constructs two hidden preferences on effects, one majority rule and one conditional rule. Tasks require at least two successful demonstrations and variation in the judgments. The intervention family uses generated directed dependencies with one variable forcibly set. The sequence family flattens four events into bits. Program behavior uses Python list operations. No program source, repository, speech, pixels or prose is provided. The representation discovery experiments and specialist solvers are separate and do not enter this score.

| Domain | Correct /256 | Accuracy | Correct choice and exact effect /256 | Constraint violations /256 |
|---|---:|---:|---:|---:|
| Python list transformations | 58 | 22.66% | 6 | 119 |
| Arithmetic | 48 | 18.75% | 1 | 131 |
| Spatial grid transformations | 41 | 16.02% | 4 | 138 |
| Four-event sequences | 44 | 17.19% | 6 | 138 |
| Interventions | 122 | 47.66% | 38 | 84 |
| **All 1,280** | **313** | **24.45%** | **55** | **610** |

The checkpoint predicted the full effect on 773 of 10,240 candidate inputs (7.55%). It violated the preservation constraint in 47.66% of cases. Interventions contributed 55 of the 67 additional successes over the nearest-example control. The other four domains together scored 191/1,024 versus 179/1,024 for that control.

## Did training improve decisions?

| Method | Correct /1,280 | Accuracy | Correct choice and exact effect |
|---|---:|---:|---:|
| Random expectation | 160 | 12.50% | — |
| ExtraTrees on demonstrations | 236 | 18.44% | 24 |
| Nearest example | 246 | 19.22% | 28 |
| Joint step 0, already pretrained | 312 | 24.38% | 56 |
| Step 250 | 309 | 24.14% | 59 |
| Step 1,000 | 302 | 23.59% | 52 |
| Step 2,200 | 313 | 24.45% | 55 |

The final checkpoint gained 5.23 percentage points over nearest example (paired 95% bootstrap interval +2.66 to +8.05). Against step 0 the gain was 0.08 points (−1.64 to +1.80). This does not demonstrate improved action choice from the joint training phase. The intervals resample paired cases inside each domain, with 5,000 replicates. They do not address unknown domains.

## Rules for the December 23 training demonstration

1. Preserve these files as the development baseline. Keep their cases, seeds, answers and generator out of training. Use the same checkpoint and inference policy for every family. Record hardware, time, training examples and checkpoint hashes.
2. Run the entire scorecard after every candidate. Show failures, the paired change from the starting checkpoint, per-domain results, constraint failures and exact outcomes. A specialist experiment can inform design but contributes no additional points.
3. Before a public improvement claim, freeze one candidate and evaluate once on fresh hidden cases and previously unused mechanisms. The existing public baseline becomes development evidence once inspected. Check for regressions and keep independent real software tests separate.
4. Describe the session as training a shared numerical decision model. A claim about understanding spoken intent needs a test from unheard audio through an inferred objective to independently checked behavior. A coding claim needs a new repository, issue, patch and withheld tests. The earlier [historical study](../field/README.md) recorded 0 accepted repairs across 181 reports with a different system.
5. The benchmark currently lacks free-form action generation, long-horizon planning, cross-task retention, direct transfer tests, creativity, raw perception, spoken requests and end-to-end software work. Report untested capabilities separately. Expand coverage in a new version while retaining this series for comparison.

From the Forma root, verify existing predictions or score another compatible Joint state dictionary. Use a separate score series for architecture changes that alter the interface.

~~~text
python -B -m evaluation.shared_score grade
python -B -m evaluation.shared_score compare path/to/candidate.pt
~~~

The scorer checks the frozen code and prediction file hashes. The generator and scorer are local to the same workspace. This is a repeatable internal diagnostic, with no external certification. No new training or public release occurred in this measurement.
