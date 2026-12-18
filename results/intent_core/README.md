# Can Forma independently reproduce a real bug?

16 December 2026 · [Case ledger and generated checks](holdout/cases.md) · [Method](METHOD.md) · [Protocol](protocol.json) · [Audit](holdout/audit.json)

**Seven stable transitions in 207 fresh issue/revision pairs. One exact output, six reported exceptions, zero confirmed reproductions without the supplied code-like evidence in a follow-up.** The system is useful for turning some existing reports into executable checks. Independent discovery from prose remains unsolved.

## What passed

Each submitted check had to fail twice on the original code and pass twice on the developer revision. Each side needed stable observations and a trace inside a changed Python module. Reference revisions were unavailable to the predictor. Programs ran in isolated Python guests. No edits were applied and no upstream test suite result is claimed.

| Report | What Forma confirmed |
|---|---|
| [sqlparse 284](https://github.com/andialbrecht/sqlparse/issues/284) | A reported TypeError on incomplete SQL disappeared. |
| [sqlparse 359](https://github.com/andialbrecht/sqlparse/issues/359) | A statement with variables stopped raising IndexError. |
| [sqlparse 672](https://github.com/andialbrecht/sqlparse/issues/672) | Deep-copying a parsed statement stopped raising TypeError. |
| [sqlparse 772](https://github.com/andialbrecht/sqlparse/issues/772) | Removing a comment preserved a required space. The exact expected string came from the report. |
| [Python-Markdown 1705](https://github.com/Python-Markdown/markdown/issues/1705) | Rendering a heading with extensions stopped raising TypeError. |
| [boltons 284](https://github.com/mahmoud/boltons/issues/284) | A sequence of operations on a multimap stopped raising KeyError. |
| [jmespath.py 65](https://github.com/jmespath/jmespath.py/issues/65) | Taking a maximum over strings stopped raising a type error. The submitted check did not require a particular maximum. |

The distinction is important. For example, eliminating an exception can leave a function returning an incorrect value. The benchmark requires observable revision-specific evidence, but that is weaker than fully recovering the user's intention. The cases all had code in the original reports.

## Where the other requests stopped

| Stage | Reports |
|---|---:|
| No executable hypothesis | 143 |
| All observations unknown, including unsupported setup | 22 |
| Some evidence available but no selected failure | 17 |
| A check submitted | 25 |
| **Total** | **207** |

Fourteen submitted checks still failed after the developer change. Three were unverifiable on isolated replay. One excluded a bad value but supplied no positive condition. The remaining seven met the stated threshold. The [full scores](holdout/scores.json) include holds and runtime failures. Some reports were feature work or maintenance, so these numbers measure coverage on the selected issue mix, not the share of all bugs Forma understands.

**Two informative misses.** In [the Markdown case involving an escaped code span](https://github.com/Python-Markdown/markdown/issues/1528), the selected check interpreted presentation characters as literal output. In [a separate case](https://github.com/Python-Markdown/markdown/issues/1246), the system transferred an assertion about a uniqueness helper to an HTML rendering request. The helper worked on its original example but was irrelevant to the requested behavior. Both remain scored as failures. A matching input type and a passing old example cannot establish action ownership.

## What the intuition learned

The trained symbol prior ranked an identifier present in new developer test lines first in 50 cases. First mention achieved 43 and most frequent mention achieved 42. There were 75 reports where a candidate name appeared in the added tests. This is a noisy proxy for attention, separate from successful execution. [Symbol comparison](holdout/salience.json)

| Check selection | Stable reproductions |
|---|---:|
| Direct literal examples | 0 |
| Explicit assertions | 0 |
| First failing candidate in source order | 5 |
| Structural evidence ranking | 7 |
| Structural ranking and learned prior | 7 |

The learned signal changed two submissions and no per-case verdicts. The [development run](repeated/cases.md) produced 10 successes out of 39, including an implication about equality and hashes. Nine successes were in one project. The difference on new projects is why the independent run matters.

## Determinism and storage

All 207 reports produced identical intent bytes, selected indices, statuses and evidence records when rerun with a different process seed. Sixty-four had nonempty graphs. This is reproducibility on this interpreter and environment, not a proof for arbitrary programs. [Repeat audit](holdout-review.json)

The 496 obligations occupied 18,356 bytes. Equivalent plain JSON used 146,197 bytes and compressed JSON used 19,919. That is an 87.4% reduction from plain JSON and 7.8% from compressed JSON. Source text, weights, provenance and execution receipts are separate. The wire format chooses among a binary reference graph and two lossless compressed options. It does not compress an entire repository into those bytes.

## Additional challenges

**A simpler control explains six of the seven successes.** After the primary run, I reused the same input reader and selected the first failing explicit assertion or reported exception, without learned ranking or derived relations. It made eight submissions and reproduced the same six exception cases. The full method found one additional exact output case, at the cost of 17 additional submissions. This [post-hoc comparison](traces/control.json) is a reason to retain the simple control and demand stronger evidence of general reasoning.

The [input study](extension/results.json) was designed after observing the main outcomes. No changes were made to the original results or predictor. Removing code-like examples modified 148 reports. Six checks were submitted in the reduced 207-case run. None reproduced. The removal also deletes some crucial data and may remove prose, so it diagnoses dependence on explicit examples without isolating pure language understanding.

A separate variant search proposed 65 literal substitutions on the original submitted checks. It chose 12 variants on base evidence alone. Seven survived repeated comparison, all from the same seven issues. These mutations explore the neighborhood of a supplied example. They are not seven new bugs. Two substituted part of a SQL keyword sequence, illustrating why syntactic mutation needs a validity model.

## Where to invest next

Make the project supply a grounded scenario when a report omits one. Derive the entry point, object construction, required state, action and observable effect from existing callers and tests. Preserve a competing interpretation and ask for the smallest fact that separates them. A candidate must show why this is the relevant interface and which postcondition should hold. Measure the next version on previously unseen reports with the code examples removed, and report supplied-reproducer performance separately.

Keep the five-hour weights and default project workflow unchanged. The new code lives in [intent_core](../../intent_core) as an opt-in research path.
