# Forma after five hours of learning

16 December 2026 · [Offline results dashboard](index.html) · [How the system works](METHOD.md) · [Frozen plan](review-plan.json) · [Verification record](verification.json)

**Keep the repair research. Do not promote the trained engine as a general software engineer.** The model learned to rank small edits and find functions. Given a real issue and a repository, it generally could not determine which behavior to change or how to demonstrate success. The result was zero proposed patches in 84 trials. The biggest problem comes before patch ranking.

## What reached the user

| Work requested | Outcome | Interpretation |
|---|---|---|
| Work from a real maintenance request | 0 patches on 84 base revisions across 12 repositories | 80 needed evidence, one held, three timed out. The original engine also produced zero patches. |
| Restore a missing implementation inside a reconstructed package | 11 previews on 89 tasks. Eight failed the extracted tests. All three initial passes failed fresh checks. | No surviving patch in this trial. The actual upstream build was outside this evaluation. |
| Write a function from examples and a description | On 217 matched tasks the trained project engine passed 30, submitted 29 wrong and held 158. | The original engine passed 28, submitted 13 wrong and held 176. More proposals came with a large increase in mistakes. |
| Write a function using the solver alone | 57 passed, 121 wrong, 349 held and 15 errors in 542 attempts | Returning the first argument unchanged passed 59. The solver solved 29 cases where that shortcut failed, yet offered no aggregate coverage advantage. |
| Locate faults and combine substitutions in an isolated routine | 172 of 192 initial passes. 158 survived a further challenge. | Fault count and position were hidden. Real code was changed artificially. |
| Fill one marked operation | 434 of 453 initial passes. 426 survived a further challenge. | The task already supplies the rest of the implementation, operation family and location. |

Several tests share source routines. There is no meaningful single overall percentage. Initial passes include the public replay, hidden examples and the first additional generated contrasts where an executable reference existed. Later challenge results remain separate. A hold counts as an unsolved task.

## What five hours bought

The [CPU training run](training/five-hours/complete.json) ran for 18,000.38 seconds and completed 615,699 optimizer updates across 32 checkpoints using 8,863,206 parameters. It started fresh. The training data included 382,252 Python routines from 12,023 repositories, 557,830 operation sites, 20,794 request and path pairs, 76,206 judged proposals and 10,962 behavior observations. The 60.9 million routine-pair exposures include repeats. Only the training partition entered gradient updates, with separate internal holdouts for path, behavior and validation checks.

The predeclared validation composite rose from 0.2031 to 0.7132 at minute 13, then fell to 0.6492. The selected model is [checkpoint 24,830](../../state/horizon/models/five-hours/best.npz). Its fingerprint begins with `11df3a80584bbcf`. The selection rule was locked before the independent evaluation. We did not change weights after seeing test scores.

| Independent measure | Initial weights | Selected at 13 minutes | Final at five hours |
|---|---:|---:|---:|
| Documentation retrieval, first place out of 20,278 | 217 | 5,038 | 3,828 |
| Documentation retrieval, top ten | 671 | 10,809 | 8,440 |
| Correct operation out of 29,337 | 2,622 | 21,626 | 20,069 |
| Unmarked repair out of 192 | 148 | 172 | 172 |
| Whole function through the application out of 217 | 29 | 30 | 29 |

These comparisons replay the same architecture at different points. The existing proposal language, memory, lexical priors and verifier still work under initial neural weights. This explains the relatively high initial repair score. In the unmarked comparison the selected model gained 25 cases and lost one against initialization. The final model traded two wins for two losses against the selected one. The early and final checkpoints were much closer in bounded repair than in retrieval. The evidence supports early learning followed by overfitting. It provides no evidence of sustained self-improvement over the full five hours.

[Validation history](training/five-hours/metrics.json) · [Independent checkpoint replay](evaluation/supplement-trajectory.json) · [Executable comparison](evaluation/supplement-endpoints.json)

## Retrieval, intent and links between concepts

A [held-out retrieval task](evaluation/semantic.json) asks for the original function paired with a description, among 20,278 candidates from 665 repositories. Another plausible candidate might also satisfy the wording.

| Retrieval method | First | Top ten |
|---|---:|---:|
| Word matching | 6,842 | 13,427 |
| Trained embedding alone | 5,038 | 10,809 |
| Fixed mix of embedding and word matching | 6,460 | 12,572 |
| Learned combined index, first probe | 3,126 | 4,362 |
| Learned combined index with expansion | 8,422 | 14,011 |
| Always take the widest indexed search | 8,428 | 14,105 |

The [combined index](evaluation/catalog.json) learns how to weight code similarity, shared terms and where those terms occur. It fits its final ranker on a separate development pool. It inspected 1,503 distinct entries on average, about 7.4% of the bank. This figure excludes the one-time index build, postings lookups and cluster routing. It is not a measured 13-fold speedup.

Expansion rescued many weak first probes but 18,663 queries reached the widest tier. Repeated comparisons averaged 1,927 per request, above the 1,615 needed by always opening that tier. When candidate pools are held fixed, lexical features alone rank 7,802 correct first versus 8,428 with the learned signal. Thus combining evidence matters. The current stopping rule still wastes work. [Matched catalog audit](evaluation/supplement-catalog.json)

A stricter check removed repeated or previously seen feature vectors on both sides. On the remaining 18,765 queries, combined retrieval placed 8,070 first versus 6,630 for word matching. The neural model alone placed only 5 of 534 queries first when description and code shared no token hashes. Conceptual transfer across very different representations remains weak. [Novelty check](evaluation/supplement-novelty.json)

**Intent remains a major weakness.** Operation recovery was 21,626 with the correct description, 21,633 without it and 21,389 with an unrelated one. Under the frequency-only control that knows the operation family, 8,890 were correct. The model clearly learned syntax and local relationships. That result cannot establish an understanding of what a user wants.

| Executable ablation | Original public examples | Fewer public examples | Wrong submissions with fewer examples |
|---|---:|---:|---:|
| Marked, 453 | 434 passes | 416 | 12 → 21 |
| Unmarked, 192 | 172 passes | 154 | 13 → 27 |
| Whole functions with more than two public examples, 175 | 24 passes | 20 | 22 → 47 |

Removing prose while retaining signatures, names and observations changed passes from 257 to 258 on 270 marked cases, 126 to 124 on 142 unmarked cases, and 23 to 26 on 174 whole functions. These include only requests whose inputs changed. Explicit behavior is doing much of the work. [Evidence ablation](evaluation/supplement-ablation.json)

### Contradictions and insufficient evidence

In a [follow-up using the 217 application tasks](reliability-checks.json), the engine held all 217 contradictory inputs. Reversing the position of the contradictory observation also produced 217 holds. That is a useful safeguard, but a single plausible observation was much harder. With one structured example, the application returned 106 previews. Twenty passed the broader checks and 86 failed. With no structured examples it held 216 times. The one wrong preview came from a request containing examples in its documentation.

For a stricter check we removed descriptions containing likely example markers, explicit function calls or assertions. This left 208 whole-function tasks with 28 passes, 28 wrong and 152 holds. The audit found no exact later input embedded as a simple same-name doctest call. This filter cannot rule out every kind of indirect clue.

On the 542 solver attempts, Forma consulted additional public observations on 252 tasks. Of 994 evidence requests, 423 eliminated candidates and 125 removed every candidate then under consideration. The observations were drawn from a supplied pool. Forma did not obtain missing facts independently from a user or a live application.

[Reversing the same public observations](order.json) changed the proposed code or whether there was a proposal on 20 of 217 whole-function tasks. Nine verdicts changed, including two passes that became wrong. Unmarked repair changed four of 192 verdicts. The solver reserves a final public check, so reversing the order also changes which example can only veto an answer. Consistency under reordering is unresolved.

## Where adaptive reasoning helps

The [marked experiment](evaluation/repair.json) starts with four ranked alternatives. When none fits it expands to 16, then at most 64. One public observation can veto the result. Across the 453 tasks, 129 unchanged placeholders already matched the observed behavior. On the remaining 324, the learned adaptive strategy passed 305. It restored the original operation in 404 total cases.

| Marked strategy | Passed | Wrong | Held | Candidate executions |
|---|---:|---:|---:|---:|
| Earlier statistical prior with expansion | 423 | 19 | 11 | 2,838 |
| Trained top four | 418 | 12 | 23 | 1,812 |
| Trained adaptive | 434 | 12 | 7 | 2,463 |
| Trained wide | 434 | 12 | 7 | 16,225 |
| Cautious, reject ambiguity | 282 | 1 | 170 | 7,155 |

The adaptive method agreed with wide search on all 453 initial verdicts, while evaluating 84.8% fewer candidates. It expanded on 22 tasks. Fewer candidate executions do not translate linearly into wall time because parsing and guest startup have fixed costs. Even the cautious setting submitted one wrong answer.

A separate [timed replay](evaluation/supplement-speed.json) interleaved all three trained search modes in one warm process on 180 hash-selected tasks. All 540 outputs matched the original run. The adaptive route took 116.6 seconds in total, versus 151.3 for wide search and 110.1 for the fixed shortlist. Median latency was 623, 914 and 623 milliseconds respectively. Adaptive search saved 22.9% of wide-search time. This measures a supplied hole in a small routine on this machine. It excludes project scanning, building the bank and model loading.

The [unmarked diagnostic](evaluation/diagnosis.json) sees a damaged routine without a fault marker. It ranks operations across positions, tries single edits and combines promising edit pairs. It received up to eight visible calls and searched a fixed language of substitutions. It passed 89 of 96 one-fault cases and 83 of 96 two-fault cases. The earlier statistical ranking passed 84 and 78. Of the 192 damaged inputs, 15 already passed finite observations. Of 56 actual two-edit submissions, 54 passed and two failed. Of the 54, 51 exactly restored the source. These results establish limited composition. The system was given the operation families, edit mechanism and a maximum search depth of two.

The [additional challenge](evaluation/supplement-stress.json) generated new inputs independently of the guesses. Original routines returned usable results on 105,098 calls across 452 functions. This refuted seven of the 434 marked passes and 13 of the 172 unmarked passes. One pass in each track had no extra valid check. The prior retained 411 marked and 146 unmarked passes. All 54 passing two-edit submissions survived these extra checks. Four of 20 passing whole-function submissions with an executable source were also refuted. The remaining ten matched application passes came from developer contracts, with different evidence. These finite tests cannot prove correctness.

## Why this fails in an actual repository

[File ranking](evaluation/ranking.json) covered 1,127 historical maintenance requests across 12 repositories, with about 1.72 million file candidates across base versions. A useful location is a path touched by the original developer patch. It is a proxy, since a different solution may legitimately edit a different path.

| Ranking | First | Any changed file in five | All changed Python files in five |
|---|---:|---:|---:|
| Word matching | 253 | 525 | 390 |
| Neural content alone | 44 | 125 | 89 |
| Combined ranking | 258 | 539 | 400 |

The separate [application trial](evaluation/projects.json) passed only a raw issue and the Python portion of its base snapshot. The dedicated retrieval benchmark's ranked list was never handed to the application. Of 84 attempts, 80 reported no checkable behavior mapped. All 81 completed attempts reported at least one named behavior with no owned examples. There were 68,717 file observations across completed runs. The [original engine](evaluation/supplement-original-projects.json) also produced zero patches. These are local trials on historical SWE-bench material, with no official project regression scores. No Docker daemon was available. [Serial retries with a larger time allowance](evaluation/supplement-timeouts.json) completed all three timed-out requests in both engines. Every retry requested more evidence and emitted no patch.

In the [matched 217-function comparison](evaluation/creation.json), 38 cases stopped before adaptive proposal generation. Another 120 held after searching. Seventeen of the 30 passes also passed by returning the first argument unchanged. Adaptive search without any new neural policy already obtained 30 passes and 28 wrong, effectively the same result as the trained system. There is no case for enabling this policy by default for whole-function work.

The [89 release reconstructions](evaluation/packages.json) provided a target name and real assertions in reconstructed Python trees. The task was to replace an identity stub. Of the 11 emitted patches, eight failed immediately on held-out examples. Here is why the other three also failed [fresh checks](evaluation/supplement-releases.json).

| Package | What the patch assumed | Counterexample |
|---|---|---|
| sqlparse | Every input has surrounding quotes | An unquoted `plain` became `lai`. |
| Click | Stripping whitespace removes terminal control sequences | The reset sequence remained intact. The original package has a test requiring an empty result. |
| chardet | Normalization always produces a lowercase string | Empty input returned an empty string. The reference returns `None`. |

For Babel's path matcher, a length comparison happened to pass the public examples. It failed when a long filename did not match a pattern. This is what the term “checked preview” currently hides. A plausible rule can fit every supplied example while violating intent.

The [continuity controls](evaluation/controls.json) were stronger. Forma reloaded the same journal, switched between two billing rules, withheld changes on a protected target and on conflicting evidence, and returned to the earlier rule when evidence changed again. The local two-function [ferry demonstration](../../build/horizon/preview-jl_1_fwk/result/proposal.patch) also generated the intended edits. The actual opt-in preview was [run on seven example projects](examples.json). Both trained and untrained adaptive modes proposed two patches. On 512 replay calls per project, the corrected ferry invoice went from 3 correct to 512, and [stockroom](../../build/horizon/preview-tpbns58d/result/proposal.patch) went from 35 to 512. The [replay](example-replay.json) executed the in-memory patched routines, combining the ferry definitions and caller without the import statements. These are familiar development controls with small checkable contracts. Both modes obtained the same results.

## How much weight to put on these effects

The paired analysis resampled entire repositories or packages 5,000 times. These descriptive 95% intervals capture variation within the measured set. They do not account for all benchmark choices, repeated experiments or unseen programming languages.

| Change from reference | Difference in percentage points | Interval |
|---|---:|---:|
| Marked repair passes vs statistical ranking | +2.4 | +1.1 to +4.0 |
| Unmarked repair passes vs statistical ranking | +5.2 | +1.0 to +9.6 |
| Real file top five vs word matching | +1.2 | −0.2 to +3.2 |
| Whole-function passes vs original application | +0.9 | 0.0 to +2.5 |
| Whole-function wrong submissions vs original application | +7.4 | +3.9 to +11.5 |

The 29 primary evaluation jobs [completed without a worker-job failure](evaluation/suite.json). Individual unsupported inputs, holds and timeouts are retained. The [audit](verification.json) checked 3,642 digests in addition to the model, implementation and data locks. Endpoint, stress, speed, evidence and novelty studies were follow-ups after selection. They did not change the selected model or original scores. The earlier exploration influenced the architecture, and this local assessment is not a blinded external competition.

## Decision and next development gate

Keep the simple word-matching baseline, the bounded index, the operation scorer and the independent execution harness. Keep automatic patch application disabled. The project engine, marked search, unmarked diagnostic and catalog are distinct paths. They cannot borrow one another's scores. Earlier memory, taste, identity and reasoning experiments do not constitute an integrated general engineer.

The next milestone should be **turning an issue into independent evidence of the intended behavior**. For a request, identify the affected execution path, state what is uncertain, obtain a reproducer or ask one targeted question, then distinguish a genuine fix from a competing shortcut. Require the reproduction to fail on the original project, pass after the change, and leave the regression suite passing. Keep held-out tests outside this loop.

For the next comparison, freeze a new set of repositories and measure the number of verified fixes, incorrect previews, holds, time and user interventions. Require an increase in verified fixes without an increase in wrong submissions on matched tasks. Do not buy another long training run until an early checkpoint shows that kind of progress. The most useful new examples would link the actual issue, failing execution, causal edit and passing regression evidence.

[Implementation and limitations](METHOD.md) · [Paired uncertainty estimates](evaluation/comparison.json) · [Training sources and split](data.json) · [Original experiment](ADAPTIVE.md)
