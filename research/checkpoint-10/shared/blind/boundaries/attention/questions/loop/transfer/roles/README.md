# How can Forma recognize a familiar rule with unfamiliar inputs?

12 December 2026 · [Transfer experiment](../README.md) · [Open architecture checkpoint](../../../../../../../../README.md)

**Decision.** Separate finding a relevant rule from working out which input plays which role. Keep broad retrieval for short rules. For a known rule with many possible input assignments, propose a few mappings, search nearby alternatives and spend some of the observation budget trying to disprove them. The last step earned its place more clearly than the trained similarity measure.

## Most useful result · use questions to challenge an assignment

We gave the system a known six-input integer condition, hid which six of ten arguments it used, shuffled the arguments and sometimes inverted the output. A matching program sees only the source condition and answers to its questions. Each of 69 conditions has two hidden assignments per study. This measures a controlled transfer skill under a known source, not general code understanding.

[Equal-budget follow-up](equal.py) · [Results](equal.txt) · [All proofs and witnesses](equal.json)

| 32 observed answers, two new seeds | Error on unseen inputs | Correct on all 512 samples | Proved / 138 | Mean ms |
|---|---:|---:|---:|---:|
| 32 ordinary observations, then search | 5.38% | 47 | 40 | 1.42 |
| 24 ordinary, then 8 random challenges | 5.12% | 47 | 43 | 2.38 |
| 24 ordinary, then 8 chosen disagreements | 3.35% | 82 | 75 | 2.66 |
| Same strategy, simple role distance | 3.48% | 81 | 76 | 2.96 |
| Same strategy, random initial assignment | 4.15% | 76 | 69 | 3.10 |

After 24 observations, form alternatives by swapping arguments or replacing one with an unused argument. Keep the best fits. Imagine their answers on a common pool of ordinary and small-integer inputs. At each step choose where their weighted votes are closest to evenly split, downweight errors and ask again. The random control samples the same pool. If none of the nearby explanations survives, reopen the wider search. The active arm reopened it 77 times versus 32 for random. It used the same observation count and more computation.

The trained active arm gained 32 proofs over random questions. The paired 95% resampling range was +15.9 to +30.4 percentage points, averaging both seeds per condition before resampling the 69 conditions. Against simple distance the range was −8.0 to +5.8 points. Six instances per arm used unsupported operations. The solver disproved 57 of the trained active arm's proposals. Its proof checks use the hidden target only after prediction. Timing includes initial observations, search and interactive challenges, excluding shared grids, descriptors, future scoring and proofs. A duplicate candidate check stopped the initial run. The rerun removes duplicate inputs without looking at answers.

In the earlier [32 plus 8 experiment](challenge.py), [results](challenge.txt) went from 38 proofs with 32 ordinary observations to 59 with eight extra random questions and 84 with eight extra chosen questions. The equal-budget follow-up changed the hidden assignments and kept the same rule set. Both studies are exploratory.

## How matching works

[Plan](plan.md) · [Metric training](roles.py) · [Training output](training.txt)

For each input, measure how the Boolean output varies with 24 supplied features, including thresholds, rank among the other inputs, equality and magnitude. The profile is the mean of each centered feature times the output coded as −1 or +1. Permuting the columns permutes the profiles. We trained a linear map to estimate profiles based on 4,096 observations from profiles based on 16. The 166,592 training examples are slot measurements from repeated draws of three-, four- and five-slot archive rules. The residual covariance sets the distance metric. Training excluded all six-slot rules.

A one-to-one assignment minimizes total profile distance. Try both output polarities. Search all single swaps or replacements around the two assignments. If nothing fits, retain up to twelve close mappings, try their neighbors and add 24 random restarts per round. Stop on a perfect observed fit or after five rounds. The random and simple controls use the same refinement budget. A first match is provisional.

## Scalability when the source rule is known

[Original evaluation](scale.py) · [Refinement](refine.py) · [Early stopping](early.py) · [Replay and symbolic examples](check.txt)

| Available inputs | All arrangements | Mean checked by refinement | Mean ms, refinement | Mean ms, first exact fit | Error, refinement | Error, exhaustive |
|---|---:|---:|---:|---:|---:|---:|
| 6 | 720 | 67 | .57 | .50 | 1.07% | 1.18% |
| 8 | 20,160 | 227 | .91 | 9.18 | 3.56% | 3.91% |
| 10 | 151,200 | 422 | 1.30 | 69.07 | 4.51% | 4.59% |

Each method saw the same 32 ordinary observations. Exhaustive search picks the first minimum-error assignment, including ties. An exact fit exists by construction. The stronger timing baseline stops at the first fitting block of 128 and reproduced every full-search prediction. At ten inputs it checked 46,716 candidates on average. The mean speed ratio was about 53× for this search phase. At six inputs early stopping was faster. Timing excludes enumeration setup for the baseline and descriptor setup for the learner. The six-slot descriptors use 39,744 bytes, plus 4,608 bytes for the shared metric, versus 1,814,400 bytes for a materialized ten-input assignment list. Enumeration could also be streamed.

[One round](scale.txt) alone had 11.59% error at ten slots. [Refinement](refine.txt) brought that to 4.51%. The interval for the difference against exhaustive search was −0.96 to +0.80 percentage points. This does not establish equivalence. In 90 of 138 runs the refined mapping fit all 32 answers yet failed later. Conversely two different mappings can be equivalent. In the first seed, case 3 used a different order and the solver proved it correct. [Timing control](early.txt) and [audit](check.py).

## Finding the rule too

[Integrated search](search.py) · [Validation](validation.txt) · [Test and retrospective results](real.txt)

This harder study reuses the [previous data](../README.md) and excludes two-input cases. It preserves the first 16 observations and all 32 calls. Rank every source rule and its inverse by a relaxed bound on profile distance. Solve the assignment for 96 shortlisted candidates, keep 32 and evaluate their single swaps, ranking on actual answers before transferring up to 16. The shortlist uses 128, 224 or 352 arrangements versus 4,224, 12,024 or 26,160 in the full index. The earlier index precomputes answers, so fewer arrangements need not save time.

| Probability loss, equally weighted by owner or package | Previous test, 31 cases | Retrospective, 494 cases |
|---|---:|---:|
| No transfer | .04237 | .04813 |
| Full index | .02843 | .03520 |
| Learned shortlist | .04107 | .04644 |
| Simple distance shortlist | .03984 | .03920 |
| Random shortlist | .04039 | .04479 |

The trained shortlist retained only 9% and 13% of the full improvement. It also took roughly 12–13 ms per case because it built candidate predictions at runtime. The six-slot result cannot justify replacing the earlier index here. The original profiles use random observations, while this model selects its first sixteen observations adaptively. That mismatch is a candidate explanation, not a measured cause.

[Follow-up](portfolio.md) · [Compact alternatives](portfolio.py) · [Results](portfolio.txt). Retaining several different arrangements per rule before ranking avoided discarding whole rules. Up to 2d−2 variants per rule reduced the stored numerical arrays from 10.05 MB to 1.88 MB, excluding shared state, objects and scratch space. Average time fell from 8.07 to 7.34 ms. The diverse version retained 70% of full-index improvement on the earlier test and 67% retrospectively. Uniform sampling beat it on the small test and lost retrospectively. Neither shortcut is a clear replacement.

## What to test next

Let several candidate rules compete while input roles remain unresolved. Ask a single question that can distinguish both the rule and its assignment. Compare with first selecting a rule and only then aligning its inputs. Keep the full index as the small-rule benchmark, charge for search and proof checks, and use independent sources before changing the architecture.

Run python -B followed by roles.py, scale.py, refine.py, early.py, check.py, challenge.py and equal.py from this directory. For archive evaluations use search.py validation test cross and portfolio.py. These reuse the parent study and require the previous environment plus SciPy. Scale timings depend on CPU load. Preserve the saved runs before regenerating outputs.
