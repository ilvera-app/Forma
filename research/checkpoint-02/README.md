# Checkpoint 02 · Which connection matters?

12 December 2026 · [Plan before scoring](plan.md) · [Checkpoint 01](../checkpoint-01/README.md) · [Research index](../README.md)

**Recommendation.** Keep directed dependencies in the shared world. Use exact links when available. Mark inferred connections as hypotheses. Do not commit to a general neural message network yet. The evidence supports tracking who reads a value. It does not show that a neural network is necessary for that bookkeeping or that the learner understands how unfamiliar values propagate.

## The mathematical distinction

Consider an input x and a caller whose helper normally supplies u. Write C(x,v) for the caller's final result after the helper runs and the value passed to the caller is replaced with v. For two possible values a and b define

    D(x,v) = 1 if C(x,v) differs from C(x,u), otherwise 0
    z = which source reaches the designated caller
    target = D(x,a) when z = 0, or D(x,b) when z = 1

Use both assignments. Input, original answer, candidate values and degree remain fixed. This is equivalent to swapping two links between two sources and two copies of the same caller, observing one copy. We executed each alternative separately. The wiring switch is experimental. It was never a claim about a naturally occurring rewire in the packages.

If D(x,a) and D(x,b) differ, any predictor seeing the same evidence in both worlds must make one mistake in the pair under deterministic binary choice. Its best possible average squared probability error for that pair is 0.25, achieved by answering 0.5. The missing information is one bit of routing. The more difficult task is learning D.

Our candidate for an unresolved connection is a weighted prediction over possible links. For weights w summing to one, predict Σ wᵢ D̂(x,vᵢ). If the link is known, use the corresponding term. Never treat a high weight as an established dependency for a proof. If two possible links imply materially different effects, prefer evidence that distinguishes them. If both effects are already established equal for the relevant scope, the connection can remain coarse for that decision.

## Data and independent checks

[Collector](collect.py) · [Interpreter wrapper](worker.cjs) · [Counts](collect-log.txt) · [Recorded interventions](observations.jsonl) · [Audit](audit.py) · [Second implementation](audit.cjs) · [Audit results](audit-results.txt)

We started with 5,440 archived rows. 4,839 had the archived clean match and required trace length. We inspected 2,700 units with multiple module items and source at most 100,000 bytes. Of these, 1,833 had a direct candidate call in the lifted function. We kept 986 variable call sites from 708 functions in 173 packages. One function may supply multiple sites. Only direct references to module definitions were considered. This is a selection of real code with mostly string inputs, not a representative software population.

For each eligible site, replay the first 64 archived inputs through the local PROJ2 intermediate representation interpreter. Require an unmodified result matching the archived encoded output on the retained cases. Keep a single occurrence of the helper at that site with supported primitive values. Exclude throws, unsupported values, long strings and failed interventions. Require at least 12 paired cases per site. The collector logged 251 unsupported pairs. The local worker used restricted Node permissions. We did not change original packages.

The candidate values came from the other results available at that site in the same 64-input pool, including later inputs. One candidate can be the original. This is a prepared menu, not a test of generating new interventions. We used 58,970 paired cases. The first eight per site were reserved for calibration, leaving 51,082 evaluation pairs. The audit replaced the intercepted call expression with a sequence that runs the original call and then supplies a literal. It matched all 117,940 intervention outcomes. Both implementations share the same interpreter and serializer. This agreement checks the intervention machinery. It is not independent proof of JavaScript semantics. The replay score is the label definition and earns no credit for learning.

## Did connection identity matter?

[Scoring code](score.py) · [Full results](scores.txt)

Five-fold evaluation kept packages, shared scoped owners and identical normalised caller keys together in 146 connected groups. This heuristic may miss related projects or join unrelated ones. The models use hand-supplied primitive categories, lengths, equality and simple value indicators. We randomised candidate order with a fixed seed. The exact-link reader scores only the selected source. The flat reader gets both sources and an explicit selector bit. The hidden-link version sees earlier change outcomes under a persistent but unnamed assignment. It selects the source whose predicted changes best match those earlier outcomes. A tie uses equal weights. This is a learned effect predictor plus a hand-written inference rule, not autonomous discovery of a project graph.

| Method | Accuracy, all worlds | Brier error, all | Error, both alternatives differ from original |
|---|---:|---:|---:|
| Flat features, hidden link | 73.09% | 0.16643 | 0.07930 |
| Average both predicted effects | 73.46% | 0.16448 | 0.07494 |
| Assume every changed value changes the caller, known link | 87.89% | 0.12109 | 0.14464 |
| Exact link, predict selected effect | 91.33% | 0.07293 | 0.07477 |
| Flat features plus link bit | 91.28% | 0.07436 | 0.07793 |
| Infer link from eight earlier outcomes | 91.16% | 0.07448 | 0.07474 |
| Deliberately use opposite link | 48.58% | 0.47980 | 0.07865 |

Brier error is mean squared forecast error. Lower is better. The 95% resampling interval across groups for the flat-with-bit error minus the selected-effect error is −0.00609 to +0.00228. No clear win for either encoding. The hidden assignment was recovered 94.30% of the time after eight examples, with half credit for ties. A [simple elimination rule](simple.py) identified 1,596 of 1,972 assignments without error on these cases by ruling out an unchanged source when the caller changed. It left the rest open. [Additional results](simple-results.txt)

**Shortcut exposed.** Of 51,082 pairs, 23,387 had different effects. Only 596 of those contrasts involved two altered candidates. On the other contrasts one candidate was the original. A rule assuming any altered value changes the result already achieved 98.73% on the contrast subset. Across all 73,482 individual altered events, the caller retained its original answer 12,371 times. Merely tracking whether a value changed cannot explain those exceptions.

In 22,400 pairs both alternatives were altered. Here the exact link barely improved average error over averaging the two predictions. The group interval for the improvement spans −0.00126 to +0.00119. This subset is dominated by cases with the same effect. High accuracy alone cannot establish that the learner knows when the identity matters.

## Could memory explain the hard cases?

[Post hoc diagnostic](hard.py) · [Results](hard-results.txt)

We isolated 596 contrasts across 123 sites in 50 groups where both candidates were altered but only one changed the caller. The diagnostic uses a different, smaller decision tree. The score asks which candidate is more likely to produce a change. Ties count half. This is a ranking test, distinct from the classification accuracy above.

| Contrast | Pairs | Tree with exact link | Add a cache of earlier effects |
|---|---:|---:|---:|
| All hard contrasts | 596 | 47.7% | 74.4% |
| At least one candidate repeated | 328 | 43.6% | 92.1% |
| Neither candidate in the earlier eight pairs | 268 | 52.8% | 52.8% |

The cache received both labelled outcomes for the eight calibration pairs, more evidence than the hidden-link reader. It averaged whether previous final results for a candidate differed from the current baseline. On a cache miss it used the tree. Novelty is relative to that site's calibration values only. Among 268 cases without a hit the tree tied 187 times. We have no convincing evidence here of reliable generalisation to unseen consequences. This post hoc diagnostic cannot decide the capabilities of larger or different models.

A concrete example is [htmlToText](../../fork_az/guided/g2/units/c0064/17.js). Its last step collapses and trims whitespace. In an archived-input replay the unmodified final result was empty. Substituting a single space still gave empty text. Substituting the text `src/**/*.tsx` changed the result. Both replacements changed the helper value. The caller's transformation decides the consequence. We read that explanation from the code ourselves.

## Revision cost

[Timing driver](timing.py) · [Interpreter timing worker](timing.cjs) · [Results](timing-results.txt)

We sampled 64 eligible units with seed 778, one site each, using 3,244 evaluation inputs. Each trial changed the assigned branch at known sites. We compared rerunning only those sites with evaluating every site's cases. All 28 comparisons matched encoded outputs. Seven trials per size, medians on this CPU.

| Sites changed | Local replay | Full replay |
|---:|---:|---:|
| 1 | 0.42 ms | 89.98 ms |
| 8 | 12.47 ms | 91.21 ms |
| 32 | 51.40 ms | 91.88 ms |
| 64 | 90.18 ms | 90.10 ms |

We supplied the changed sites. Results exclude parsing, discovering dependencies, startup, cross-site interactions and proof checking. The separate cache-only timings in simple-results.txt show that rebuilding all rows can be faster than many individual updates. This is no end-to-end speed claim.

## What to build next

Keep evidence records, directed links and local revision. The predictive part should estimate likely consequences and focus attention. For exact claims, use the actual transformation, scoped proof or an explicit unknown. When verification is cheap, use it. A flat model with an explicit selector was competitive. A general neural graph is still an open option.

The unresolved question is learning a transformation that transfers beyond repeated values. Freeze a new benchmark with two genuinely altered values, novel relative to earlier cases, and include unchanged outcomes. Compare the same readers with access to the caller's operations, an interpreter and a learner given equal time. Keep the written rules and their costs visible. No human-written whitespace or category exceptions should count as learned intelligence.

## Reproduce

From the workspace, Python with NumPy and scikit-learn runs score.py, simple.py and hard.py against the saved observations. Use Python -B and the paths under Forma-research/checkpoint-02. Collection and interpreter checks also require Node with permission support, the original project archive and its saved Windows paths. Run collect.py first only to regenerate the observations, then audit.py and timing.py. Timing and execution limits are machine dependent.
