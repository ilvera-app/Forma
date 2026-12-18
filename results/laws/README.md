# Why Forma stops before a real repair

16 December 2026 · [Earlier project evaluation](../horizon/README.md) · [Prototype decision](checkout.json)

**The project engine asks for a named routine with literal examples before it can plan most changes. Real software issues often define a relationship across actions, objects and outcomes.** The previous 84 historical trials produced zero patches. This study localizes one early bottleneck. It does not establish that resolving that bottleneck would make the rest of the system succeed.

## What the evidence says

The [issue split](lock.json) contains 1,042 requests from ten repositories. It excludes the 84 earlier full project trials and the Django development case. File ranking had previously been evaluated on these repositories. The learning target here is different. No upstream repository was imported, and no new reference tests were supplied to the repair path.

| Diagnostic | Result |
|---|---:|
| Public requests yielding a literal example through the existing brief parser | 5 / 1,042 |
| Developer test edits yielding a literal example through that same parser | 14 / 1,042 |
| Requests with at least one reconstructed Python test file | 1,026 / 1,042 |
| Requests with at least one added or changed assertion identified | 844 |
| Requests where the project's assertion parser recognized any such assertion | 25 / 844 |
| Individual assertion statements recognized before ownership checks | 60 / 5,629 |

The second row is a diagnostic using the wrong parser for test code on purpose. The final rows use the actual project assertion parser after reconstructing the test files. The [coverage audit](coverage.json) applied historical test diffs in memory, parsed 1,656 of 1,675 Python files and retained failures. Assertions here include Python assert statements and expression calls whose name contains “assert”. The 5,629 count excludes 378 separate exception or warning contexts. Method or namespace calls appeared in 1,491 assertion statements, instance context in 1,772 and keyword arguments in 764. These counts overlap. A syntactically recognized example can still fail ownership or execution checks.

A [small text classifier](../../intent_laws/induction.py) used word and character features to rank eight potential kinds of check. The local archive's separate 19,008-row training split had no test patches. Instead we held out the complete evaluation set and the development example, then used a pool of 1,128 other historical reports, excluding each target repository from its fit. The labels are approximate patterns in added test lines. Predictions were locked before scoring. The developers' tests were subsequently used as diagnostics. Only 897 issues had at least one recognizable category.

| Prediction | Most frequent prior | Text model |
|---|---:|---:|
| First prediction matched at least one check | 655 | 655 |
| First two predictions matched at least one check | 716 | 745 |
| First two included all recognized categories | 490 | 526 |

The [model](shapes.json) chose equality first on 1,030 requests. It has not learned reliable intent. Even perfect prediction of “equality” would leave the setup, action, operands, ownership and acceptable changes unknown.

## A law that can be tested

A historical Django report, `django__django-14164`, describes a conversion that should be idempotent. The report approves one output and explicitly identifies a subsequent result as wrong. The [research path](../../intent_laws/relations.py) distinguishes approved behavior from observed failure and represents a unary operation F with two obligations.

- The anchor is F(x) = y. This rejects an identity operation when x and y differ.
- The relation is F(F(x)) = F(x). Check it across varied inputs. An anchor and variation are important because a constant program also satisfies the relation.

The original source yielded `en_US` and then `en_us`. The prototype bound the direct import to the base revision, reproduced the failure and generated 28 checks. Variations of the approved example are conjectures. They are never presented as human instructions. Three deletion candidates failed. Four of twenty literal-substitution candidates fit. The [sealed experimental change](development.patch) normalizes a separator before splitting. It is an analysis artifact and was never applied to the user's files.

| Independent table replay | Original | Proposal | Developer |
|---|---:|---:|---:|
| Existing examples | 10/10 | 10/10 | 10/10 |
| Added examples | 2/6 | 6/6 | 6/6 |
| Added inputs absent from the search probes | 2/5 | 5/5 | 5/5 |

The [verification](developer-checks.json) applied both diffs to separate in-memory copies, extracted the resulting routines and executed their literal cases in the guest. The full Django environment was not run. The report was selected after reading it. The law vocabulary and edit search were supplied by us. Only this one report of 1,127 matched the strict transcript pattern. Do not treat it as an independent solve rate.

## Why the candidate was withheld

The proposal was stable on 95 additional single-separator inputs but matched the developer on only 67. It was stable on 392 extended strings and matched on 147. Some generated strings may be outside the supported language format. Disagreement signals an unresolved scope question. It does not prove the developer intended every generated behavior.

Let f be the old behavior and g an idempotent candidate. Construct a second candidate h that returns x when f(x) = x, otherwise g(x). On a common domain of total functions, h is idempotent. For an old fixed point this follows directly. Otherwise g(x) is a fixed point of g, and h leaves it unchanged in either branch. Consequently, the same idempotence law can coexist with different answers about which old behaviors to preserve. The alternative must still satisfy the approved anchors.

We [checked the construction](guard.json) on all 10,779 pairs of endofunctions with idempotent g over domains of size one through four. In 4,151 cases h differed from g. This is a mathematical ambiguity check, not an intelligence score.

The subsequent [repository-only preview](../../intent_laws/checkout.py) reads the old test table and the issue, with no developer patch as input. This guard was built after seeing the differential results. It is a post-hoc safeguard. It recovers ten existing cases from a local tuple, loop and unittest subtest, then checks two behaviors across 67 inputs. Five distinguish them. Its final decision is to withhold the patch and ask whether `to_locale('en_us')` should preserve `en_us` or normalize it to `en_US`. The public report describes `en_us` as a bad output in a different context. That does not specify the correct treatment of `en_us` as an input.

## Architecture decision

Represent each claim with its source and revision, the affected interface, required setup, action sequence, expected relation, exceptions, preservation constraints and unresolved alternatives. Let a learned model propose and rank such claims. Use execution to disprove claims and select the smallest observation separating viable alternatives. Reserve developer evidence for grading. Checking a conjecture against consequences of that same conjecture never certifies intent.

The next gate is to recover a runnable failing check from a previously uninspected request and base checkout, then show that the same check passes on the hidden developer revision. Measure over all eligible requests, including unresolved ones, and report behavior on an unchanged control. Prioritize objects, fixtures and exceptions. Do not broaden patch generation until this starts working. No default project behavior or frozen five-hour model was changed.

## Run locally

From the Forma directory, using the existing archived source and local guest environment.

```powershell
python -B -m unittest intent_laws.test_laws
python -B -m intent_laws.checkout --demo
python -B -m studies.final_review
```

The separate CLI also accepts a checkout directory and a request text file. It supports a narrow explicitly anchored unary string transcript with a direct import and literal table regression tests. It cannot safely infer arbitrary fixtures, dynamic dispatch, environmental state or free-form prose. The test-table compiler inspects source statically. It does not execute setup or certify import behavior. The historical evaluation is preserved separately.
