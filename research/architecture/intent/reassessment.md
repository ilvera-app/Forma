# Forma · What broke before training at scale?

13 December 2026 · [Mathematical design](mathematics.md) · [Training decisions](training-design.md) · [Unchanged gates](contract.md)

**Decision under review.** Keep Chapter 4 open. Pause file ranking and model fitting. The owner wants Forma to notice problems and form intentions to investigate them independently. That makes a distinction urgent. A report of a problem can justify concern while assigning Forma no task at all.

## A new reading of the saved failures

I joined [proposals and labels](relations/bridge.json) to [agreement decisions](relations/review.json) by source file and zero-based example index. All 156 keys aligned. Compare sets exactly, including the sign and target of each relation. The middle column counts the entire cohort. The last column includes only instances where the three proposals agreed without conflict.

| Authored software requests | Exact after splitting | Exact among agreements |
|---|---:|---:|
| Empty target set in the rubric | 2/18 | 1/5 |
| One or more target relations | 84/138 | 57/63 |
| Total | 86/156 | 58/68 |

The whole-turn model also got only 2/18 empty sets right. Splitting improved the other group by one. Agreement sent 88 cases for review. Among the five agreed empty-target *cases*, four predictions invented work. Eighteen examples are too few to estimate deployment prevalence. An empty label means no requested relation under this rubric. It says nothing about whether an independent investigation would help.

All ten agreed errors, classified by hand after inspection. These are symptoms and might have several causes.

| Symptom | Archived positions | What must be distinguishable |
|---|---|---|
| Report or recollection became a request | trial 71, 74 · transfer 38 · mask 30 | Source, time, attribution, current request, possible concern |
| Wrong target | trial 36 · mask 13 | Attachment of an omitted subject across clauses |
| Request became prohibition | trial 49 · mask 4 | Saving a spare copy, negation ending before a new instruction |
| Missing targets or operation | trial 62, 51 | A three-object list, implicit translation |

The [review counter](relations/guard.py) checks lost or reversed edit vetoes specifically. Its zeros cannot describe all polarity errors. The two sign errors above go in the opposite direction and involve backup and installation. Future reports must show both directions for every operation, alongside exact whole-request scores. No historical grade is changed.

The [original Git matrix](goals/results.json) shows a different failure. Of 23 missed clear requests, **22 were deferred** and one acquired an unwanted time requirement. All three false confirmations arose from one ambiguous question evaluated against three record windows. The [later encoder](relations/README.md) improved exact results from 37 to 51 of 60 and positive links from 71 to 107 of 120, yet produced seven false confirmations. A single confidence threshold has no demonstrated solution here. Score requests and affected records separately.

## Whole architecture audit

| Chapter | Evidence and limit | Design decision or dependency |
|---|---|---|
| 1 · Representation | [Scoped pass](../foundation/README.md) on supplied structures. A correct graph operation can preserve a mistaken interpretation perfectly. | Keep versioning and branch isolation. Require learned bindings and a way to challenge a missing concept. |
| 2 · Perception | [Assisted selector](../perception/transfer/selection/README.md) made 30 wrong matches and missed 36 valid saves in 240 checks. The supplied reference passed all. | Keep search advisory. Preserve a required person even when absent from calibration. Independent transfer remains open. |
| 3 · Memory | [Ownership repair](../memory/finish-results.md) accepted 160 valid controls and withheld 320 wrong or missing owners across repeated conditions. Inputs still declare changes. | Keep scoped receipts. Test discovery of changed dependencies, goal supersession and persistence of unresolved concerns in live use. |
| 4A · Sensitivity | [72/72 with simulated answers](README.md), then a hidden joint cause escaped detection. [Structural access](interactions/structure/README.md) changes what can be known. | Preserve combinations and record what the probes could never distinguish. |
| 4B · Intent | Failed. [Generated dialogue](meaning/README.md) reached 992/1,000 versus 13/32 on fresh authored states, losing 7/15 prohibitions. [The relation representation](relations/evidence.md) omits time, identity and exceptions. | Change the prediction target before increasing compute. Data, supervision and model capacity are still confounded. |
| 4C–F · Partner, taste, signals, replay | No integrated pass. [Retrieval](grounding/current/expansion/README.md) found 627/800 first-five hits but only 34/182 full multi-file sets at five. | Keep retrieval as a source of candidates. Require human choices, independent signal ablations and restart tests. |
| 5 · Alternatives | No qualified open-ended generator. Handed-in alternatives hide search failures. | Separate generating, predicting consequences and choosing. Compare under equal budgets. |
| 6 · Attention | No qualified scheduler. Selecting only familiar evidence can hide a veto or a new type of failure. | Reserve exploration, track omitted evidence and compare to uniform and risk-based search. |
| 7 · Verification | Scoped mechanisms exist. No general proof that inferred obligations are complete. | Test wrong specifications separately from wrong implementations and unsupported environments. |
| 8 · Improvement | No qualified self-improvement loop. A shared blind spot can survive repeated self-grading. | Independent outcomes, frozen judge, rollback and old-skill regressions. |
| 9 · Integration | No qualified shared system or superiority result. | Follow one evolving project through the [integrated gates](../../checkpoint-10/README.md), including real costs. |
| 10 · Scale | Deferred. More examples of the same observational ambiguity cannot resolve it. | Require Chapter 9 and the [scaling decision](../scale.md). |

This audit uses existing reports and saved predictions. No model was retrained or requalified. Existing chapters have useful scoped results. No result here establishes the general ability to recognize an arbitrary human goal. The [next decision](training-design.md) concerns which distinctions can be taught and measured.
