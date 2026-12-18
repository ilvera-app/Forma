# Deterministic intent and independent reproduction

16 December 2026 · [Protocol](protocol.json) · [Data inventory](holdout-data.json) · [Development results](calibration/scores.json)

## The unit of intent

A check describes a transition from a specific setup, through one action, to an observable outcome. A signed relation says which outcomes are allowed. The evidence record keeps the source, binding, revision and interpretation separate from the operational graph. Human prose is the input. Python syntax still represents actions at the execution boundary.

The [compiler](../../intent_core/algebra.py) interns shared setup prefixes and action references. Python syntax is normalized, simple unambiguous local names can be renamed, and an equality assertion against a literal can share a representation with the equivalent input/output example. It does not reorder stateful operations. It chooses the shortest of three lossless transports for the same ordered obligations. The storage comparison counts only the executable content. It excludes the issue, source tree, ranking metadata, the common decoder and diagnostics.

The observation calculus has three outcomes. A test can pass, fail or be unknown. Missing dependencies, a failed setup and no trace of repository execution are unknown. In a conditional check, the antecedent must actually hold. Otherwise the observation is uninformative. A failed desired comparison and a recorded bad output have different meanings. Removing a bad value alone does not establish a correct replacement. Conflicting explicit claims on the same bound action veto submission.

An example is a report where two objects compare equal but their hashes differ. The relevant obligation is conditional. First establish equality for the specific pair. Then check their hashes. A change that merely makes the objects unequal cannot earn credit for the second check. Similarly, a test learned from another input can be used as a precondition for a new one. The [repository reader](../../intent_core/ports.py) extracts a reusable action context, substitutes a proposed input and retains the old observation as a guard. These are bounded templates, not a general language for all programs.

## Where the intelligence comes from

- [Readout](../../intent_core/readout.py) recovers statements, explicit roles and dataflow ancestors from issue text. [Hypotheses](../../intent_core/hypotheses.py) and [relations](../../intent_core/relational.py) produce competing interpretations. The supported operators and extraction rules are engineered.
- A [small trained prior](prior.json) uses 12,936 mentions from 1,861 older issues. Its target is whether a name appears in added developer-test lines. None of its training repositories are in this evaluation. This is noisy supervision for attention. It does not tell Forma what the correct answer is.
- [Selection](../../intent_core/agent.py) uses the base checkout and ranks up to 36 hypotheses per issue. It can submit one currently failing check per strategy. The primary ranking combines structural evidence and the learned prior. Matched comparisons include the structural ranking without the prior, first available failure in source order, explicit assertions, and literal examples. They share the extraction environment. The literal comparison is an adapter inside this experiment, not a rerun of the whole original application.
- The [guest runner](../../intent_core/guest.py) imports project Python from an in-memory revision inside a fuel-limited CPython WASI process. The only mounted directory is the read-only interpreter library. No repository imports run on the host. Native extensions, project data files, network services, some standard-library modules, optional libraries, external dependencies and full build environments may be absent.

## What was held out

The [data owner](../../intent_core/pairs.py) paired closed public GitHub issues with explicit closing references in commit messages. It selected a commit whose first-parent diff touched an apparent runtime Python path. Filtering uses names and metadata. No particular test outcome was required. A link can point to a broad merge or a partial fix. A reported issue may actually describe a feature, maintenance request or documentation change. Archived issue bodies can be edited after a change. The study is a fresh local retrospective comparison, not a blind external certification or proof of historical information availability.

The development projects were more-itertools, humanize and python-semver. The independent pool contains 207 reports across 12 other repositories, selected from 1,381 closed reports with 249 issue links passing the link filters. The sample is concentrated in sqlparse and Python-Markdown. Some libraries were present in earlier unrelated studies. These issue/revision pairs were collected for this run. No claim is made that the libraries themselves have never been seen.

## What counts as a reproduction

The predictor is a separate process. It receives the report and base Python files, without issue ID, commit message, reference diff, developer tests from the future revision or post-change outputs. The owner seals all predictions before the revision grader evaluates any selected program. The [grader](../../intent_core/trial.py) decodes the frozen bytes, runs each unique selected check twice in fresh guests on each revision, and requires stable observations, a failure before, a pass after and trace evidence of a changed Python path on both sides. A matching filename alone earns no credit. Evaluation failures, unchanged failures, ambiguity and abstentions remain visible.

A reproduction demonstrates a behavioral distinction that coincides with the commit. It does not establish causal uniqueness or full user intent. Exact values, predicates, expected exceptions and guarded relations are separate from the weaker condition that a reported crash disappears. Negative-only constraints are excluded from the primary successes. No patch is generated by this study.

A secondary [attention comparison](../../intent_core/salience.py) ranks callable names from the report and checks for their occurrence in added developer tests. The candidate names are locked independently. This is a retrieval diagnostic, never a reproduction score.

## Local use

From the Forma directory, with the original workspace and guest available, use an issue text file and a Python checkout. This emits a structured candidate or a request for evidence. It does not edit the checkout.

```powershell
python -B -m intent_core path/to/project path/to/issue.txt
python -B -m unittest intent_core.checks
python -B -m intent_core.audit
```

The previous five-hour model, project engine and scores remain separate. This prototype runs through the opt-in intent entry point.
