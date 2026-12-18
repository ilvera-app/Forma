# Chapter 4 · Language experience and multiple goals

13 December 2026 · [Inspect all 156 software cases](replay.html) · [Methods and sources](evidence.md) · [Chapter requirements](../contract.md)

**Decision. Keep a variable set of proposed relations. Keep intent interpretation advisory.** The strongest improvement came from learning where separable requests begin and end. It held on artificial combinations of public language data. It barely transferred to software tasks with shared targets, negations and omitted context. None of the three software experiments passed its complete promotion rule.

## What the public language test established

The [outside control](outside.md) used the first eight training utterances per class from [CLINC150](https://github.com/clinc/oos-eval). With those 1,200 examples, TF-IDF means got 2,740/4,500 single intents correct. Frozen [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) means got 3,704/4,500. Both used the same cosine comparison. At a cutoff set on validation examples to retain roughly 95% of in-scope requests, the encoder accepted 271 of 1,000 out-of-scope requests. Simple word features accepted 830. These are offline retrieval results. [Numbers](outside.json) · [Script](outside.py)

The [boundary model](parts.py) learned three token labels from 1,200 single requests and 1,800 artificial mixtures built only from the public training split. It predicts the number and extent of requests before classifying each. Only the comparison reading the whole sentence received the right number of goals. The reference segmentation control also has the correct boundaries.

| Input | Whole sentence with count | Split on “and” | Learned boundaries | Given boundaries |
|---|---:|---:|---:|---:|
| 4,500 original single requests | 82.3% | 79.9% | 80.1% | 82.3% |
| 4,500 joined pairs | 27.1% | 63.6% | 61.6% | 67.7% |
| 1,500 joined triples | 4.8% | 0.1% | 30.6% | 56.7% |

Exact unordered label sets. The triples used “plus” and “as well as”, which were excluded as training separators. The pairs always used “and”, which helped a simple splitter. The learned reader recovered the right count in 4,034 pairs and 854 triples. It passed the [predeclared improvement test](parts.md), including the limit on single-request regression. These combinations reuse the same public test records and are not natural multi-intent conversations. No exact support/test text overlapped. Public pretraining exposure is unknown. [Full results](parts.json)

## Three software experiments

1. **Learn a relation for each proposed action.** The [first test](plan.md) produced 28/40 familiar sets versus 22/40 for the prior fixed-state model, 24/40 with random token vectors and 9/40 with pooled features. Only 3/16 unfamiliar action sets were correct. On a three-item request the model both protected and proposed editing Flint. On eight identical-wording focus controls, removing selection reduced 8/8 to 0/8. [Results](report.json)
2. **Show the action examples earlier.** The [guided model](transfer.md) received similarity information before choosing the relevant words. It got 3/16 new-action cases versus 7/16 with the original model and 4/16 with the matched blind version. It reversed three edit prohibitions on the fresh set. Relabeling the descriptions changed the identifiers as expected. Reject this version. [Results](transfer-results.json)
3. **Hide action identities from the binding model.** The [masking test](mask.md) used exact word references supplied through example cards. Renaming recognized actions and project names to arbitrary symbols preserved all bindings. It got 10/16 unseen actions versus 9/16 when identities were visible and 12/16 with the original contextual model. No fresh edit reversal occurred. All four paraphrases without a recognized anchor failed, and earlier cases still had reversals. Keep the permutation check, not an assumption that all verbs will be known. [Results](mask-results.json)

### Why the chapter remains open

A [software transfer audit](bridge.json) ran the frozen boundary predictor unchanged on all 156 authored requests. It split 30, fixed two and broke one. Complete answers moved from 85 to 86. On 96 multi-edge requests the change was 55 to 56. The edit reversal remained. On a Copper design review and Willow test request, one fragment wrongly attached testing to Copper as well. A boundary is insufficient when fragments share scope.

A [post-trial disagreement check](review.json) asked for review whenever the whole-turn, split and masked proposals differed or contradicted one another. It flagged 88/156 requests. Of the 68 left, 58 were right. Ten shared mistakes rule out agreement as a proof. No actions ran.

On the [earlier Git task](../goals/README.md), a separate pretrained sentence classifier improved the 37/60 clear interpretations to 51/60 and 71/120 positive links to 107/120. It still missed one ambiguous request and produced seven false confirmations versus the earlier three. These were exposed regression cases. All Gate B requirements still apply.

## Architecture recommendation

Encode the language once, keep multiple candidate spans and object references, and pass their alternatives to project memory. Preserve the unsplit turn so that fragment-level reasoning can be challenged. A command and an explicit restriction on the same target must remain a conflict. An absent restriction never establishes permission. The [archive](relations.sqlite) stores numerical proposals and evidence vectors. The [second archive](guided.sqlite) records the failed guidance run. Neither replaces the previous memory.

The next useful data is full software conversations with the actual selected object, prior correction, later edit and observed result. Train on contrasts where changing one qualification changes only one relationship. Hold out entire projects and independent human requests. No automatic self-training on these guesses.

## Replay

[Implementation notes](evidence.md) cover the model, assumptions and basic commands. Run parts.py for the boundary experiment, mask.py for identity masking, bridge.py and guard.py for transfer and disagreement, then replay.py for the offline viewer. parts.py downloads public text and fits the boundary model locally. The inspection helper uses the original contextual model.

```powershell
python -B inspect_turn.py "Update Willow but keep Copper untouched."
```
