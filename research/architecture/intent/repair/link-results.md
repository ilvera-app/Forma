# Chapter 4 · Remembering which action a later instruction means

13 December 2026 · [First protocol](references.md) · [Cross-turn protocol](dialogue-plan.md) · [Recount](link_audit.json) · [Chapter gates](../contract.md)

**Decision. Retain explicit action references in the research design. Keep all predictions advisory.** The model fixed both earlier “skip it” failures. It still confuses reports with assignments, and an earlier sign error can survive a correct link. No chapter gate was relaxed or closed.

## One trace

“Run the suite for Fjord, but skip it for Dawn.” The previous reader proposed testing Fjord and prohibiting edits to Dawn. In [saved record 222](link_predictions.json) the learned reader located a test on Fjord at token 2. At token 7 it inferred a negative reference targeting Dawn. A single earlier source was present, so the resulting restriction was on testing Dawn. Swapping the two names swapped the two targets. There was no lookup for those words in the inference code.

A [new reader](link_model.py) predicts direct events and references per object and token. For references it predicts the new sign and a relative source address. The [resolver](link_reader.py) implements the supported addresses “unique”, “first” and “last”. It copies only the operation. The new target and sign come from the referring event. Missing sources and nonunique unqualified references stay open. On turns without a predicted reference the earlier model supplies the result. A negative source followed by an explicit positive request can therefore have opposite signs on different objects.

These address types, the object inventory, focus and action descriptions were supplied. The [training generator](link_examples.py) annotates sources and signs. The learner used 3,250 generated turns and 2,100 earlier examples, on CPU with the existing encoder. This demonstrates use of a limited learned pointer. Arbitrary references, middle elements of long lists, changed project identities and chains of references remain open. The model cannot infer permission.

## Initial frozen comparison

[60 cases](link_cases.txt) · [All scores](link_results.json) · [Inputs and artifact hashes](link.freeze)

| Group | Prior reader | Nearest earlier action | Learned address |
|---|---:|---:|---:|
| One earlier action | 0/20 | 20/20 | 20/20 |
| Two earlier actions, explicit choice | 1/12 | 6/12 | 12/12 |
| Unclear, preserving known actions | 0/12 | 6/12 | 11/12 |
| Direct instructions and background | 14/16 | 13/16 | 13/16 |

Exact means all signed edges and correct unresolved status. The prior reader cannot express unresolved status. It got the edges alone right on eight unclear cases. All 12 unclear cases were flagged by the new reader, but one gained an extra target. The nearest-source and learned variants have identical event predictions. Only their link selection differs. The comparison with the prior model also changes data, supervision and network weights. The 1/32 to 32/32 improvement on clear references cannot be attributed entirely to the pointer. The two-source control gives the cleaner comparison.

The [recount](link_audit.py) checked that the correct earlier signed event, source order, target and new sign were present on all 32 clear cases. Removing history failed all 32. Reversing the input batch preserved predictions. No exact token overlap with the training examples was found. All tests are authored here, many in mirrored pairs. Templates, actions and address types overlap training by design. These are development results.

The primary trial failed its ambiguity and direct-control thresholds. On the prior 252 cases the 156 software turns, 16 reports and first 40-turn challenge remained at 130, 11 and 30 exact. The second 40-turn challenge improved from 27 to 29. Both lost restrictions returned. No previously correct edge was removed on those 252 cases. Six missing prohibitions on the oldest set remain.

Renaming items reduced clear reference success to 29/32 and lost two prohibitions. Nine of 60 full records changed, including differences in duplicate span predictions. A follow-up [three-vocabulary control](stable_results.json) re-encoded the same turns under fixed aliases assigned by first mention, then averaged model logits. It reached 32/32 clear, 12/12 unclear and 14/16 direct. This was post-trial, costs three encoder passes and assumes reliable single-token identity recognition. The normalization check verified equivalent encoder text after renaming, with unused identifiers allowed to differ. The first manifest-order assertion failed for unmentioned items. Sorting those unused identifiers fixed the check before grading. Both hashes remain in the freeze log.

## Across a restart

[32 two-turn cases](dialogue.txt) · [First results](dialogue-results.json) · [Saved Chapter 3 copy](dialogue.sqlite)

The first turn was encoded independently and written to a copy of the pinned Chapter 3 database. The test closed and reopened the store before encoding the second turn. Wrong session, project, revision, changed item order, missing entry and altered payload controls were rejected. These checks assume a trusted stored context. A hash cannot certify the original interpretation.

| Method | Clear links | Unclear | Direct controls | Lost prohibitions |
|---|---:|---:|---:|---:|
| Follow-up alone | 0/16 | 4/8 | 0/8 | 8 |
| Saved events | 15/16 | 8/8 | 8/8 | 1 |
| Re-encoded full dialogue | 15/16 | 8/8 | 8/8 | 1 |
| Full dialogue with aliases | 15/16 | 8/8 | 8/8 | 1 |
| Repaired whole-turn handoff, exposed replay | 16/16 | 8/8 | 8/8 | 0 |

The follow-up-only control is graded against the combined goal. It lacks necessary history by construction. The first four variants missed the source or answer in the same backup example. The [repair](handoff_links.py) recovers a sole previous operation from the earlier model when a span is unavailable. It records whole-turn provenance rather than inventing a word position. When several unlocated operations compete the handoff does not invent an order. The [retained-state variant](stable_links.py) also checks candidate spans against the earlier predicted state. The [repaired results](handoff-predictions.json) were identical across those two variants. This is a regression repair after inspection.

## What broke when the same reply followed different histories

[Stress cases](counterbalance.py) · [First replay](counterbalance.json) · [Retained state and aliases](retained.json)

Eight assignments and eight historical reports were each followed by four identical follow-ups. All variants recovered 28/32 assigned combinations. “Back up Forest” became a prohibition in the initial interpretation. That one incorrect sign accounted for the four misses. Learning a correct link cannot rescue a wrong source.

Under the conservative rubric for the historical turns, the first reader left 24/32 open. Retaining earlier predictions raised this to 28/32, and aliases to 32/32. The rubric withholds when the previous turn describes past work. This is a policy assumption. A human might intend to reuse a historical operation on a new target. In particular, past work must not become a fresh assignment on the earlier object just because a later instruction refers to it. The next design should separate known past events from previously requested actions and compare possible readings with independent human judgments.

**Remaining decision.** Keep source identity, target, sign and provenance as separate fields. Preserve unresolved references on restart. Test the polarity of unfamiliar multiword actions under changes of focus, target and tense before promotion. No claims of independent human validation, continuous learning or permission to act.

## Reproduction

Run python -B link_audit.py here for a model-free check of the pinned inputs, saved pointers and repaired two-turn results. Using the local CPU dependencies, run link_trial.py, dialogue.py, handoff_links.py, counterbalance.py, stable_links.py and retained_trial.py with python -B to regenerate development reports. To retrain in a separate copy run link_examples.py then link_model.py with the earlier cached training data. Training rewrites the model and can change the pinned digest.
