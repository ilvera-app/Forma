# Chapter 4 · Can a dialogue update several goals at once?

13 December 2026 · [Frozen first plan](plan.md) · [Initial results](results.json) · [First test questions](authored.txt) · [Earlier Gate B failure](../goals/README.md)

**Keep the learned state update as a research prototype. Gate B stays open.** No proposed intent grants permission to act. The weights and saved outputs are local development artifacts.

## What was learned and what was supplied

[The model](model.py) learns to convert a turn into several numerical changes at once. It uses word embeddings, hashed character fragments, local convolutions and five learned attention distributions over the words. It processes the same sentence once per candidate object in a batch. The caller supplies the object manifest, selected item and previous state. Exact name lookup replaces a manifest name with a marker for this object or another object. No inference-time phrase dictionary, hand-written clause splitter or search over possible combinations is used.

For each object, five 64-dimensional features feed separate probability distributions. Each head learns how much probability to put on keeping the old value. Supervision is the intended state after the turn. No token alignment or per-word goal labels are supplied. The probability vectors and hidden features survive restart. Only the five selected discrete values feed back into the next turn. The network has no open-ended memory of language.

| Position | Meaning of numerical values |
|---|---|
| 0 · Receipt | 0 absent, 1 personal, 2 shared, 3 personal at the specified time, 4 unresolved scope |
| 1 · Tests | 0 absent, 1 requested, 2 avoid |
| 2 · Performance | 0 absent, 1 requested, 2 avoid |
| 3 · Visual review | 0 absent, 1 requested, 2 avoid |
| 4 · Edits | 0 absent, 1 requested, 2 prohibited |

These categories, identifiers and labels were supplied. A new task type cannot be represented just by setting more flags. There is no dependable out-of-domain detector. An ungraded paraphrase asking for research on intent was mapped to a shared receipt. This is strong evidence against using the model as a general interpreter.

## First comparison

All exact scores require equality across both items and all five positions. The generated stress turns have four simultaneous instructions. Training had one to three. Test item names were unseen. Wording and the generator are shared in this synthetic test. The 24 separately authored cases use new phrasing. Both sets are development data.

| Method | Four instructions / 1,000 | Authored / 24 | Same final question / 12 | Selected item / 24 | Corrections / 12 |
|---|---:|---:|---:|---:|---:|
| Linear phrase baseline | 249 | 9 | 7 | 18 | 4 |
| Neural, 1,250 turns | 736 | 9 | 3 | 20 | 9 |
| Neural, 12,500 turns | 987 | 9 | 8 | 22 | 9 |
| Full neural without prior state | 81 | 9 | 3 | 22 | 0 |
| Full neural without selection | 494 | 3 | 0 | 0 | 0 |

The full neural model retained 2,558 of 2,562 active cells expected to remain unchanged in the synthetic test. This includes instructions that repeat a prior value. On the corrections it retained 106 of 108. The context test predicts each first turn before processing the identical question “Did it save?” with the predicted state. The earlier mistakes persist. Removing selection marks both items unselected, an input outside training. It measures dependence on the supplied signal. It does not show the model can infer where a person is looking.

All three first-plan research thresholds passed. On ordinary phrasing the larger model made an edit request out of an explicit prohibition. On the earlier 80 Git questions it got 37/60 clear scopes and withheld 18/20 ambiguous ones. Simulating the resulting decisions gave 14 false matches, worse than the earlier three. The model was never authorized to make a change. Median initial full-model inference on two items was 7.50 ms and p95 was 11.74 ms on this CPU. Timings exclude loading weights.

## Second experiment · Can more varied examples fix transfer?

[Plan](contrast-plan.md) · [Changed data generator](augment.py) · [32 fresh prompts](fresh.txt) · [Scores](follow-results.json) · [Predictions](follow-predictions.json) · [Both encodings](comparison.sqlite)

The second 12,500-turn model used the same architecture and epochs. Half the generated turns varied target position, negation, quotations and background text. The 32 fresh prompts were written before the second run. They are internal development cases, not independent human data. This intervention changes multiple factors together, so no individual factor gets credit.

| Metric | First full model | Varied training |
|---|---:|---:|
| Fresh whole states | 8/32 | 13/32 |
| Fresh active-cell precision | 49.1% | 82.0% |
| Fresh active-cell recall | 47.5% | 69.5% |
| Prohibited edits incorrectly requested | 4/15 | 0/15 |
| Prohibitions lost, including reversals | 14/15 | 7/15 |
| Generated four-instruction states | 987/1,000 | 992/1,000 |
| Exposed 24 authored cases | 9/24 | 16/24 |
| Earlier Git false confirmations | 14 | 20 |

The follow-up cleared the narrow five-case improvement threshold. The Git regression worsened. Neither model is suitable for live decisions. No operating model was promoted.

Two requests used the same words with target names exchanged. The second model assigned tests to Juniper and speed measurement to Harbor, then reversed both assignments when the names changed. It also correctly reversed which of two items to edit and which to protect. But “Don't change either Juniper or Harbor” protected only Juniper. “Benchmark Harbor, read only please” dropped the restriction. Silence about a restriction cannot count as authorization.

**Next design question.** Can a learned representation of relationships connect an action to several targets, qualifications, people and evidence without a fixed list of task columns? Test it against these frozen failures and new dialogue histories where only the scope changes. Retain the veto on publishing inferred actions. Require independent human judgments before calling this natural-language understanding.

## Local inspection

Run from this directory with the local Python, CPU PyTorch, NumPy and scikit-learn. The inspection command does not modify the project.

```powershell
python -B propose.py "Check for bugs. Also review the design. Keep it unchanged."
```

The initial full model returned [0,1,0,1,2] for the selected item and zeros for the other. See [inspection code](propose.py) for passing the prior array, another selection and another model. The default weight file is [net12500.pt](net12500.pt). The [state archive](meaning.sqlite) extends a copy of the previous history with the numerical features and links to their inputs. Rebuilding locally replaces derived files. Use fit.py, evaluate.py, augment.py and follow.py in that order. The [training generator](data.py) is separate from the model. The [frozen hashes](frozen.txt) identify the original training and grading files.
