# Can Forma invent and reuse a reasoning procedure?

15 December 2026 · [Run a discovered loop](inspect.html) · [Initial study](summary.json) · [Dimension study](dimensions/summary.json) · [Review test](challenge/summary.json)

**Decision.** Preserve synthesis from examples, reusable procedures and the search for complementary intermediate results. Keep the learned ranking and private reciprocal solver experimental. Do not promote either to the default coding engine. The clearest gain came from making the results of learned procedures available as new coordinates for further reasoning. The scoring formula intended to decide when to reuse them still makes poor choices.

## A concrete invention

Given 24 paired graphs with five vertices each, [Forma](../../forma/procedures.py) found the following program on proposal 284. The reference measured reachability by explicitly traversing paths. The student saw only examples.

~~~text
repeat until unchanged
    x = x OR compose(x, x)
~~~

Composition links two vertices when a middle vertex joins them. This program doubles the maximum covered path length per iteration. It rediscovered a known closure algorithm. We supplied a relation representation, identity, transpose, Boolean operations, relational product, bounded repetition, the search procedure and a termination limit. We did not supply a reachability instruction, its name, a closure template or the desired program. The induction is bounded by the supplied language and examples.

The [training run](../../studies/discover_procedures.py) solved 17 of 18 initial transformations on 14 additional seven-vertex graphs. It saved 15 multi-operation programs. For each of 60 further training exercises it compared trying a procedure with starting from scratch. A beam search explored 10,217 distinct scoring expressions to choose reusable operations. It used the effects of applying candidate skills to example relations and the measured search cost. The [learned library](skills.json) contains the actual executable trees and reuse formula. A shared procedure remains an untrusted proposal until checked in its new context.

## First study · reuse

[Protocol](../../studies/PROCEDURES.md) · [Per-task results](scores.json) · [Audit](audit.json)

96 withheld transformations, with 60 checks per transformation at 6, 9 and 15 vertices. One error or nonterminating result fails the entire task. The first 80 transformations combine simpler concepts. Sixteen named tasks use separately defined graph questions. The following times sum the worker's measured search durations, excluding training, grading and process setup. Each method can try up to 12,000 proposals. A proposal has different cost in each method.

| Approach | Exact /96 | Wrong | Held | Seconds |
|---|---:|---:|---:|---:|
| Straight-line primitives | 21 | 3 | 72 | 1.31 |
| Scratch with loops | 27 | 4 | 65 | 13.22 |
| Always allow the library | **62** | 6 | 28 | **2.23** |
| Fixed top five by training gain | 33 | 14 | 49 | 5.89 |
| Shuffled training gains | 45 | 6 | 45 | 3.65 |
| Learned reuse | 56 | 6 | 34 | 4.31 |

The learned score beat shuffled supervision but failed to beat retaining every skill. Unconditional access won 38 tasks and lost three relative to scratch. It solved just 2/24 branching tasks. The selection rule solved eight. This suggested a representation problem when multiple partial results were needed.

## Second study · learning a new representation

[Protocol](../../studies/DIMENSIONS.md) · [Results](dimensions/scores.json) · [Audit](dimensions/audit.json)

The [new search](../../forma/dimension_search.py) treats each intermediate program as a possible coordinate. If two positions with the same coordinate require opposite answers, that coordinate is insufficient. Search tries a second coordinate, groups positions by their two values and infers the truth table from evidence. A contradictory table is rejected. An unobserved table entry is left unknown. The library and learned ranking remained frozen.

| Approach | Exact /96 | Wrong | Held | Seconds |
|---|---:|---:|---:|---:|
| Scratch | 13 | 0 | 83 | 51.02 |
| Always allow the library | 46 | 4 | 46 | 8.98 |
| Sequential composition | 45 | 4 | 47 | 4.03 |
| Intermediate coordinates and learned table | **74** | 6 | 16 | **1.00** |
| Same with learned ranking | 69 | 8 | 19 | 1.04 |

The coordinate method solved 36/48 branched tasks against 3/48 with ordinary library search. All 74 successful solutions used a stored procedure. Of these, 52 learned a terminal table. There were 33 wins and five losses relative to ordinary library search. The roughly ninefold timing gain includes a different search design and proposal cost. It is not a lossless speedup or a general measure of coding speed. The mechanism for constructing and testing coordinates is engineered. Their constituent expressions and readout are learned.

## Third study · diagnosing and revising a mistake

[Protocol](../../studies/CHALLENGE.md) · [Scores](challenge/scores.json) · [Audit](challenge/audit.json) · [Post-score replay](challenge/replay.json)

On 80 more transformations the [review loop](../../forma/gap_search.py) compared candidate programs from different subsets of the evidence. It could ask six new questions at 11 vertices and try a second search up to 24,000 candidates. Grading required 60 withheld synthetic answers and 12 real static import graphs per task. The latter are overlapping 24-module neighborhoods extracted from Forma's explicit from-imports, with graph inputs stored in the frozen protocol. This tests transformations on repository data. It does not evaluate writing or fixing code.

| Review | Exact /80 | Wrong | Held | Seconds |
|---|---:|---:|---:|---:|
| None | 58 | 6 | 16 | 1.13 |
| Random | 67 | 4 | 9 | 3.17 |
| Disagreement-directed | 67 | 4 | 9 | 6.12 |

Both review policies refuted three initial answers and changed the same outcomes. They asked different questions on only 14/80 tasks. All nine gains came from the nested group. Eight additional solves came from initially withheld cases and one from a repaired proposal. More search and new evidence are confounded. Random review was cheaper. The reviewed solver got all 12 project graph cases right on 70/80 transformations.

The [versioned book](../../forma/procedure_book.py) replayed the three contradicted cases in temporary stores. It blocked the original guesses on reopening. Case 15 acquired a new compound program, passed a separate review, and recalled it from new examples. Case 70 stayed unresolved. Case 79 also passed 40 new examples and was recalled, yet its frozen grade shows three failures on harder inputs. Temporary stores were discarded. A finite check is not a semantic guarantee. Receipt validity, source scope and freshness matter.

The [post-score cycle test](challenge/cycles.json) revealed a specific alias. The rule requested lengths zero, six and twelve. The inferred procedure allowed any multiple of six. A twelve-node cycle cannot distinguish these interpretations, but a five-node cycle can. On an eleven-node cycle the program predicted 121 connections instead of 33. Adding that observation blocked recall under the original evidence key after reopening. This is a local veto, not global deletion of the procedure. Two of four erroneous programs survived every cycle tested. The diagnostic earns no benchmark credit.

## Hidden reciprocal reasoning

These are separate endpoint-only experiments under the earlier hidden-device interface. The graph synthesizer did not invent this solver. [Projected effects](../../forma/projected_pair.py) introduces a Boolean variable per side, subtype, input signal and action to represent the next visible bit. Observations constrain this variable and the successor separately. This shares constraints across histories. No private state labels cross the interface. All methods are charged for up to 384 resets and 2,000 presses.

[64-system protocol](../../studies/PROJECTED.md) · [Scores](hidden/mutual/summary.json) · [Audit](hidden/mutual/audit.json)

| Solver | Exact worlds /64 | Goals /256 | Wrong | Held | Seconds |
|---|---:|---:|---:|---:|---:|
| Previous checked | 21 | 150 | 12 | 94 | 66.05 |
| Projected effects | 27 | 165 | 11 | 80 | 61.49 |
| Projected with fallback | 28 | 187 | 32 | 37 | 64.17 |

The projected method lost 17 previously successful requests. Higher coverage from fallback carried a substantial error cost. A further [48-system test](../../studies/REUSE_PAIR.md) compared a [symbolic ordering program](../../forma/shape_program.py) synthesized from 94 earlier consistent reciprocal programs. Search tried 2,143 distinct ranking behaviors. On balanced displays it solved 70/96 against 62 for the checked solver. On skewed displays it solved only 16/96 against 46. The unranked projected solver recovered 23/48 exact worlds against 19 for checked, but gave 16 wrong offers against eight. [Scores](ordered/mutual/summary.json) · [Audit](ordered/mutual/audit.json)

## Scope and next decision

The studies are local and same-author. Workers receive numerical examples or anonymous measurements and commit before hidden scoring. Test fingerprints exclude earlier tasks on a separate finite panel, which cannot establish universal semantic novelty. New studies used earlier failures as development evidence. No external certification or general intelligence claim follows. [Audit code](../../studies/procedure_audit.py) recomputes scores and compares the packed interpreter with a separate NumPy matrix evaluator on 47,952 program-input pairs. The hidden tests additionally compare graph behavior over reachable pairs of states.

Next, learn which counterexamples expose overgeneralization and whether a learned procedure transfers under a changed distribution. Require gains over full-library search and random review without additional wrong offers. Retain the checked reciprocal solver until both coverage and reliability improve.

### Reproduce the checks

From the Forma folder, using the existing Python environment including NumPy and python-sat, run these modules. Use a fresh output location for new acquisition experiments. The historical records reject changed results.

~~~powershell
python -B -m studies.procedure_audit first
python -B -m studies.procedure_audit dimensions
python -B -m studies.procedure_audit challenge
python -B -m studies.procedure_audit projected
python -B -m studies.procedure_audit ordered
python -B -m studies.procedure_book
python -B -m studies.procedure_cycles
python -B -m studies.procedure_view
~~~
