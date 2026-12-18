# Learning and reusing operations

15 December 2026 · [Run the project demonstration](../../README.md#learned-operation-demo) · [Plan](../../PLAN.md) · [Audit](audit.json) · [File manifest](manifest.json)

**The strongest result is transfer to a different task.** On 65 unseen text-to-table tasks, a solver with no operation library completed 18. The first learned library completed 22. After studying previously verified programs, Forma completed 25. On demand it could obtain one more recorded example, raising that to 29. A complete table requires a printed Python function returning the entire correct list for every evaluated line.

These results concern small string transformations. The integration is opt-in. The active coding agent and earlier evidence remain unchanged.

## What Forma invented

The [induction engine](../../forma/discover.py) starts with string primitives, an interpreter and a supplied search procedure. It tries short sequences of operations on training examples, identifies varying fragments of the desired output, and replaces concrete separators with parameter slots. A sequence earns evidence only when the observed effect is present across the task. Repeated useful shapes become reusable programs.

For each matched output fragment the teacher averages its fraction of each target's length and adds one for a complete match. It accumulates evidence across distinct tasks and divides by the square root of the number of steps. A pattern needs at least two supporting tables. The strongest 48 are retained. The [assembler](../../forma/assemble.py) searches for a common path across the examples' output positions. A step must advance them consistently using a shared expression or a shared literal. Constants in generated code can come from the visible examples. Neither test names nor hidden output strings enter that search.

* The first teacher saw 114 string tasks with 2,065 demonstrations from the [SyGuS 2019 PBE SLIA track](https://github.com/sygus-org/benchmarks/tree/13c8deb68a873635879c9a69bc78caebd340f646/comp/2019/PBE_SLIA_Track). It used direct literal equalities. There were 514,449 charged primitive evaluations. It did not receive reference programs.
* One learned pattern takes a separator as a parameter, splits an input and returns its second field. Fifteen training tables supported that sequence. Another selects the last field from the split and takes a prefix.
* The [experience learner](../../forma/experience_ops.py) then studied 104 programs that passed the first evaluation. That evaluation was closed before reuse. It gained 21 more sequences and generalized repeated integer bindings into two variable patterns, which produced 39 further variants. One pattern extrapolated beyond observed field indices −3 through 3. Successful programs on the next test used indices such as 6 and −7.
* The resulting archive contains 108 entries, including variants. It does not contain 108 independently proven general algorithms. The interpreter, primitive calls, output decomposition, parameter vocabulary, search costs and checking procedure are engineered. Forma learned which sequences to reuse and how to bind their parameters. Inventing an entirely new primitive remains open.

[Initial training](library.json) · [Expanded archive evidence](experience.json) · [Original protocol](../../studies/DISCOVERY.md) · [Cost controls](../../studies/DISCOVERY_COST.md)

## 1. Independent string transformations

The external [Microsoft PROSE benchmark suite](https://github.com/microsoft/prose-benchmarks/tree/8e3349ae8575c2615926b76170b287b6dddb5a73) includes synthetic and externally sourced data. This run used its Transformation.Text section. Of 354 tasks, 16 had insufficient eligible observations and two repeated a whole table. The other 336 contained **no exact training input**, even under the stricter post-run audit. Supported examples use one to four printable string inputs and a printable string result, each at most 256 characters. Two observations were visible. Every remaining supported call had to pass. The 7,399 held calls include tasks with no proposal. Those tasks received no credit. This is a local evaluation protocol, not an official PROSE score.

| Method | Evaluation cap | Proposed | Passed | Wrong proposals |
|---|---:|---:|---:|---:|
| Previous learned engine | 420 | 37 | 21 | 16 |
| New solver without library | 120 | 143 | 79 | 64 |
| With learned library | 120 | 139 | 78 | 61 |
| New solver without library | 420 | 157 | 87 | 70 |
| With learned library | 420 | 171 | 95 | 76 |
| New solver without library | 1,200 | 175 | 89 | 86 |
| With learned library | 1,200 | 192 | **104** | 88 |
| Learned search restricted to one output fragment | 1,200 | 94 | 71 | 23 |

The previous engine used a different grammar and search procedure. The 21-to-95 comparison at 420 includes those engineering changes. The contribution at the same new grammar and budget was **87 to 95**. The lowest budget lost one task. At 1,200 the learner won 22 cases and lost seven against the empty library. The exact paired test gives p = 0.0081 under a task-independence assumption. Tasks cluster into 32 categories. Names account for eight of the 15 net wins. On 168 tasks with at least eight hidden calls the counts were 54 versus 46. On 335 tasks with varying output, 103 versus 88 passed.

Of the 104 passes, 68 used a learned pattern, 19 combined two or more computed fragments, 14 did both and nine invoked at least two learned patterns. Only six of the original 48 patterns appeared in passing programs. One pass was purely literal. The single-fragment control disallows adding literal fragments as well as combining computed fragments, so the 33-pass difference includes both effects. The main model still offered 88 wrong answers and could find no answer on 144 tasks.

[Source and exclusions](split.json) · [Frozen choices](freeze.json) · [Full results](scores.json) · [Per-task ledger](ledger.json)

### Could any collection of shortcuts do this?

After opening the scores, three [diagnostic libraries](../../studies/discovery_control.py) were generated using training inputs alone. They kept the trained library's size, sequence lengths, parameter counts and priority credits. No target outputs determined the sampled sequences. They reached **104, 93 and 99** at the same 1,200 cap. One tied the learned library. This weakens claims that the teacher alone explains the string result. The same three libraries reached 16, 19 and 19 whole tables on the follow-up, versus 22 for the original learned library. These controls are exploratory.

The 1,200 learned policy used 403,200 primitive evaluations, including the individual steps of learned sequences. Its assembler also performed 143,147 fragment checks versus 93,157 without learning. No assembly cap was hit. In a separate interleaved timing check, an untrained solver at 1,600 attempts obtained 94 with similar summed worker time. At 3,600 it obtained 105 using 1,169,455 primitive evaluations. This larger search recovered nearly all the difference. The evidence supports a gain in search efficiency.

[Target-blind controls](control.json) · [Second-task controls](table-control.json) · [High-budget replay](audit.json)

### Seeking evidence on demand

The [question policy](../../forma/assemble.py) compares surviving programs on a set of unlabelled calls. The [evidence owner](../../studies/discovery_oracle.py) releases at most one requested observation. A separate [revision process](../../studies/discovery_revise.py) filters or re-runs search after a contradiction. The remaining test results never enter selection.

| 319 eligible tasks | Replies obtained | Passes on untouched final calls plus original two | Passes on every supported call |
|---|---:|---:|---:|
| No assistance | 0 | 96 | 92 |
| First available example | 319 | 103 | 101 |
| Active question | 216 | **108** | **102** |

The active policy gained 12 final-call passes and lost none against no assistance. The stricter all-calls gain was ten. It spent an extra 36,000 primitive evaluations. It revised 13 choices and found nine new proposals after refutation. Proposals can still fail. The first question policy spent 144 queries on cases without any initial program and could not recover them. The later table and project paths also retry missing programs. The evidence source is a local recorded example service or project assertion. There is no autonomous internet search or unrestricted execution of external code.

## 2. Transfer to tables

[Protocol locked before table scoring](../../studies/DISCOVERY_TABLES.md) · [Split](tables.json) · [Scores](table-scores.json) · [Additional rows](tails.json)

The next independent task class was PROSE Split.Text. Of 97 tables, five failed the shape rules and 27 had conflicting or too few eligible rows. Twelve lines with earlier inputs were excluded. The 65 retained tables contained 359 fields including 106 constant fields. The new goal was a list of strings for each input line. The framework decomposes it into scalar goals, then emits and tests a complete list-returning program. Each initial policy used 430,800 primitive evaluations. The expanded library had no prior access to these tables.

| Method | All fields correct together | Correct fields | Correct varying fields | Whole-table proposals |
|---|---:|---:|---:|---:|
| No learned library | 18/65 | 217/359 | 111/253 | 30 |
| First learned library | 22/65 | 227/359 | 121/253 | 36 |
| Expanded from verified experience | 25/65 | 231/359 | 125/253 | 36 |
| Expanded plus up to one requested row | **29/65** | **244/359** | **138/253** | 34 |

These counts require all bounded calls, up to 64 per table beyond the visible two. Expanded versus empty won nine whole tables and lost two. The paired p-value is 0.065 under independent tasks. Treat this as a promising result in one domain. Of 231 correct expanded fields, 17 invoked an extrapolated sequence and 15 a transferred sequence. Use of an operation does not establish that it was necessary. The expanded learner also solved fewer fields than the first library on seven tables and more on four.

The active arm requested 47 rows, switched 12 choices, found five new proposals and spent 120,000 additional evaluations. On just the untouched portion plus the visible two, expanded solved 27 whole tables and assisted solved 29. The full-call measure includes the requested evidence. Five complete assisted proposals were wrong. Another 31 tables had no complete proposal.

The tail audit considered 63,006 additional eligible rows across 18 tables. It evaluated the prior passing field programs through the internal interpreter with early rejection on mismatch. Two previously accepted fields failed, leaving 242. Seven of the 29 complete assisted passes had additional eligible rows. All seven survived **4,701 extra inputs**. A separate guest replay sampled the additional inputs for complete programs. The other 22 complete passes had no extra eligible rows. This does not certify unobserved inputs.
## 3. Intent influences search

The [reader](../../forma/intent_bridge.py) scores the available operations from the request and influences which paths are explored and which matches are preferred. It uses the frozen previous intent model and text encoder. No method-specific language map was supplied. The test paired masked first paragraphs from the [CPython 3.12 manual](https://github.com/python/cpython/blob/v3.12.0/Doc/library/stdtypes.rst) with direct literals from [string tests](https://github.com/python/cpython/blob/v3.12.0/Lib/test/string_tests.py) and [Unicode tests](https://github.com/python/cpython/blob/v3.12.0/Lib/test/test_unicode.py). It gave one visible example and reserved 177 more calls across 14 signatures for 11 methods.

| Condition | Complete signatures | Held calls |
|---|---:|---:|
| No request | 4/14 | 63/177 |
| Permuted descriptions | 3/14 | 66/177 |
| Original descriptions | **7/14** | **95/177** |

All seven successful answers directly selected an existing unary string operation. The task is small and the frozen encoder's pretraining exposure is unknown. This supports a narrow effect of text on executable behavior. It cannot establish multi-step language comprehension. The PROSE solver did not receive descriptions or category labels.

[Manual protocol inputs](manual.json) · [Frozen choices](intent-freeze.json) · [Scores](intent.json)

## 4. Recognizing insufficient knowledge

A missing match, competing programs and a failed check are distinct signals. On the first test, 29 of 76 disagreeing proposals passed all calls. Of 116 remaining proposals, 75 passed. These groups also differ in evidence availability. Agreement is insufficient to certify correctness.

An additional [exploratory confidence model](../../studies/DISCOVERY_RISK.md) learned from the observed 192 first-test proposals and their later outcomes. Its forecasts were frozen before inspecting the table grades, after the separate table grader was launched. It did not control the benchmark. Among 283 offered table fields it accepted 121 at a 0.75 threshold and got 105 right. The 121 shortest programs also got 105 right. Its discrimination AUC was only 0.529. At half coverage it lost 117 to 124. **Do not use the confidence estimate for automatic approval.** The demonstrated safeguards are evidence ownership, counterexample checks and holding unsupported proposals.

[Risk results](risk-scores.json) · [Project smoke test](demo.json)

## Computation and repeatability

| Measured work | One worker | Four workers |
|---|---:|---:|
| Full training, cold | 25.63 s | 8.25 s |
| Full training, warm workers with training cache cleared | 25.39 s | 7.81 s |

The [incremental teacher](../../forma/learn_ops.py) schedules larger lessons first. The same 114 unchanged tasks took 0.016 s to recombine from cache, with **zero new training**. Distinct content and budget keys determine reuse. Cold, warm and cached passes reproduced every original training trace and learned weight. The [compiled search](../../forma/compiled_discovery.py) caches operator schedules based on type, size bound and punctuation. It matched every frozen primary program and ranking. For all 336 cases the four-worker median warm times were 2.37 s without learning at 1,200, 2.81 s with learning at 1,200 and 5.39 s without learning at 3,600. Timing excludes intent encoding, independent guest checks and project loading.

[Fit parity](refit.json) · [Timing samples](speed.json)

## Try it locally

From the Forma directory in PowerShell, run the following command.

~~~powershell
python -B -m forma.discovery_agent .\examples\routes "Build the route label using the third field, a slash, and the first field."
~~~

The [demo project](../../examples/routes/labels.py) was written for integration testing after the benchmarks. It is excluded from all scores. The cheap scout found no program. The agent consulted its archive and initially chose the last field and case-folded the text. A recorded assertion with an extra field disproved the first choice. The original prototype retained an unnecessary case conversion and held on verification. The revised preview now compares a neutral reading and favors fewer transformations after a disproof. It produced the following program and passed all five checks, two withheld from selection.

~~~python
def compute(x0):
    return ((x0).split('|'))[2] + '/' + ((x0).split('|'))[0]
~~~

The [project agent](../../forma/discovery_agent.py) can use up to three owned assertions and always reserves at least one check. Its revised policy has only a smoke test. The benchmark policies remain frozen at a single extra reply. The preview has no permission to edit the project. Optional `--remember` writes a local evidence receipt under state/discovery/project-memory. The smoke test stored one demo receipt. The second subject retrieved that peer episode after rechecking ownership, revision and example behavior. The episode did not increase the library size. A change to the project revision invalidates it. A protected subject held.

## Audit and next decision

The [manifest](manifest.json) records 138 file digests and the local environment. The raw archives, unmasked answers and exact call logs stay local under [state/discovery](../../state/discovery). The scripts separate prediction, evidence lookup, revision and grading with content hashes. They do not provide a secure evaluation enclave. All opened cohorts now count as development data.

~~~powershell
python -B -m studies.discovery_audit
python -B -m studies.discovery_grade
python -B -m studies.discovery_table_grade report
python -B -m studies.discovery_risk grade
python -B -m studies.discovery_live
~~~

Results and timing receipts are immutable. Rerunning timing experiments requires a separate clean research state. Score checks use the saved guest observations. Original guest scripts are [string verification](../../studies/discovery_guest.py) and [whole-table verification](../../studies/discovery_table_grade.py).

**Keep the prototype separate.** A useful next test would move the same induction and evidence mechanism to a fresh non-string domain, with multiple target-blind operation banks fixed before evaluation, matched compute and an independent executable reference. Improvements on large repositories, long-horizon software changes, creative judgment and general autonomous intelligence remain unmeasured.
