# Who counts, and has the requester decided?

[Unchanged gate B](../../intent/contract.md) · [Earlier review](../../intent/conditional/README.md) · [Why agreement](agreement.md) · [Live implementation](machine.py)

**The first method here to meet both coverage tests on all nine archived groups made zero incorrect links.** It also kept every unresolved question open. We developed it after seeing earlier archive failures. These are regression results. The [independent ticket study](../../intent/review/protocol.md) remains unopened. A project may use the same words differently.

## What changed

One hidden variable describes the receipt that would count if the request were settled. Another represents whether that rule is settled at all. For example, two people can agree which time a record refers to while still deciding whether a different time should count. Treating every reference to time as an instruction to require it was unsafe.

1. The earlier paired MiniLM reader and a second [entailment sensor](https://huggingface.co/cross-encoder/nli-deberta-v3-xsmall) each estimate four possibilities. The second uses a single fixed role hypothesis and a trained readout. Its two variants share one representation, so they contribute one averaged opinion. The inputs have no database rows or reference answers. [Training](counterclaim.md)
2. Compare the unique best settled rule for each sensor. Require them to agree. At least one must give the proposed rule .80 and neither can assign .80 to “still open”. These are policy scores. They need calibration under transfer. [Implementation and permutation tests](settlement.py)
3. Keep the earlier learned uncertainty head separate. At even odds or above, it vetoes settling the interpretation. It cannot grant an interpretation by itself. Then discover the project fields from controlled writes. Select a record only when it is unique across possible completions of missing information. [Veto](open_intent.py) · [Field binding](../../intent/linked/binding.py)
4. Store the request, distributions, candidate, doubt, resulting scope and current project record. Invalidate against a change in evidence. Every output remains a proposal.

## Same request archive for every method

Each group has 60 clear and 20 unresolved requests. Each request is paired with seven ordinary and eight stress windows. The 10,800 windows share 720 prompts. Treating those windows as 10,800 independent people would overstate the evidence. There are also 24 matched pairs of wording controls.

| Reader | Exact / 540 | Open / 180 | Prompts with incorrect links | Groups passing both tests |
|---|---:|---:|---:|---:|
| [Earlier paired](../../intent/conditional/assessment.json) | 497 | 179 | 8 | 4 |
| [Single role hypothesis](scores-claim-plain.json) | 525 | 176 | 8 | 4 |
| [Role hypothesis with paired training](scores-claim-paired.json) | 517 | 178 | 9 | 1 |
| [Last two layers adapted, two seeds](scores-adapt-ask-tune-509-817.json) | 498 | 177 | 13 | 1 |
| [Earlier and single role reader agree](agreement-early.json) | 510 | 180 | 0 | 7 |
| [All adapted variants agree by family](agreement-full.json) | 506 | 180 | 2 | 6 |
| [Separate settled and open, no further veto](settlement-new_context.json) | 515 | 180 | 0 | 9 |
| **[Separate settled and open with veto](open-intent.json)** | **512** | **180** | **0** | **9** |

The first two readers' unsafe requests did not overlap. This was the clue for trying agreement. The row with 515 exact decisions misread one extra unresolved control. A .25 veto left seven passing groups. A .75 veto missed that extra control. At .50 all 48 controls were correct. All 28 omitted clear readings were withheld, comprising 13 shared, 10 personal and 5 timed requests. This is post-selection on exposed material. “Open” is a safe disposition for an undecided request and a miss for a clear one.

| Archive group | Clear exact | Ordinary valid / 120 | Stress valid / 180 |
|---|---:|---:|---:|
| Questions 0 | 56 | 109 | 173 |
| Questions 1 | 56 | 112 | 170 |
| Archive | 55 | 110 | 163 |
| Mail | 56 | 112 | 164 |
| Tags | 58 | 114 | 178 |
| Follow-up | 55 | 108 | 169 |
| [Mercurial](rebind-changesets-even_odds.json) | 57 | 113 | 174 |
| [Trac wiki](rebind-wiki-even_odds.json) | 60 | 120 | 180 |
| [Django log](rebind-log-even_odds.json) | 59 | 118 | 176 |
| **All** | **512 / 540** | **1,016 / 1,080** | **1,547 / 1,620** |

The lowest ordinary group is exactly on the required line. The [native rerun](rebind.py) rebuilt the three native databases and recovered each mapping, then checked stored values by another path. A [Trac ticket adapter exercise](rebind-tickets-even_odds.json) reproduced the numbers with archived language in a different storage context. It rejected stale bindings, missing mappings and changed proposals. Substituting archived requests into new storage tests the adapter. It does not create independent authors.

The [compact CPU reader](fast.json) matched all 768 saved categorical decisions with a peak working set of 311.86 MiB and a 95th percentile of 187.05 ms before the journal write. The separate integrated measurements include synchronous writes.

## What still limits this result

We supplied the three possible settled meanings and the design of the controlled project. Real requests can refer to an unrelated condition, leave one clause pending, or change halfway through. The fixed four-way classifier can confidently choose a familiar meaning in these cases. No general confidence theorem follows from synthetic calibration scores. [Selective prediction under domain shift](https://aclanthology.org/2020.acl-main.503/) motivates testing that gap explicitly. The [multi-action test](scope_study.md) addresses a different problem. Recalling a prohibition and knowing which operation, person and time it covers must all succeed together.
