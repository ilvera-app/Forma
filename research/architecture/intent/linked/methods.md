# Evidence, method and replay

[Findings](README.md) · [Initial plan](protocol.md) · [First freeze](freeze.md) · [Revision](revision.md) · [Last transfer](confirmation.md)

## Data boundary

All models used the existing local MiniLM encoder on CPU. The data consisted of earlier training-only examples and newly authored training situations. The grade prompts came from the same research process. New requests were separate from training and hashed before scoring, but the author of the tests knew the method. The system was tested on a supplied five-field interface and a supplied vocabulary of twelve actions with up to three named objects. The record type, actuators, possible observations and scoring windows were furnished by the harness. The experiments do not establish unsupervised discovery of that vocabulary, working with arbitrary repositories, or a full world model.

I did not contact external reviewers or use their identities. The earlier 64 crossed examples and eight delayed decisions were replayed with supplied judgments. The earlier plan for two independent readers and author follow-up is still unmet. Following the authorization to experiment, I ran the machine-only comparison separately without treating it as qualification. Three public software packages were used locally for test persistence. Trac and Mercurial were installed into this study's ignored directories. Django uses the Chapter 2 environment. All generated native projects are disposable.

## What was optimized

Order the observations as an exact row, a time change, a person change and a joint change. Assume matching file, content and reference. A bit is one when that row could be linked in isolation. Codes 3, 15 and 1 represent the three committed scopes. Code zero is a **hold** signal. It collapses several reasons for withholding. It is never proof that no real record exists.

The [joint head](forecast.py) places a distribution over sixteen four-bit responses. Its loss is the negative log probability of the linked target plus the mean negative log probability of each observed bit. The [revision](crossed.py) adds 0.45 times the mean negative log probability of whether each perturbed row agrees with the exact row. These deterministic projections influence training while using the same evidence. Only four response vectors are supervised. The larger output alone cannot be credited with discovering new meanings.

In the first comparison the direct classifier, independent bit learner and joint learner each used the same 3,849 texts, three seeds, 13 epochs, encoder, pooling, batch order and optimizer schedule. The last layers and objectives differ. Their update counts match but computation per update can differ. The smaller-data joint control used 1,747 texts. The revised joint learner used 5,053 texts and ten epochs on each of three seeds. The old and revised effect models used 9,400 and 14,504 rendered training rows respectively. The revision is a warm start, combining new examples with a random sample of previous ones. It changed data and the training procedure together. The gain cannot be assigned uniquely to architecture.

The 0.80 score policy was a fixed operating choice. Scores are not calibrated and the four-to-one loss intuition in the code does not prove optimality with multiple distinct wrong answers. The first paired policy combined several readers and was selected using the exposed development archive. It has a larger compute budget than the direct control. [Development failures](development.json) include the candidates that were not selected. [Additional scores](probabilities.json) compare mean log loss with a floor of 1e-12 and sum-of-squares probability error per request. The revised joint learner had lower average log loss on Trac and Django than the original direct reader but a serious error still escaped. The direct reader was not retrained on the revised corpus. No general architectural advantage follows.

## Record acquisition

[Binding](binding.py) starts with one baseline and three coded interventions. Each of five inputs changes in a different nonzero pattern. For each input, look for exactly one output column with that pattern, then check value agreement in all four observations. With binary changes, three comparisons can encode seven nonzero patterns. This assumes a deterministic, directly comparable observable field. It cannot resolve aliases that always change together, an omitted control, an unknown transform, or a source that falsifies observations. Missing and tied bindings fail closed.

The evaluator first writes predictions. A separate path then reads the actual records.

| Project | Observation | Independent grade |
|---|---|---|
| [Mercurial](native.py) | Python repository view | Native log and cat commands |
| [Trac wiki](wiki.py) | Reopened page versions | Read-only SQLite query |
| [Django admin](django_log.py) | Anonymous joined SQL columns | Django ORM records after reconnecting |

These paths share the backing data. Their agreement cannot prove the identity of a human operator. The original seven windows cover three qualifying singleton shapes, three mismatched core fields and a duplicate. The eight additions include both fields changed, competing matches and a four-row window. These are selected subsets. “Unique” always means unique within the declared window. Scores reuse prompts across windows and therefore cannot be treated as independent samples. The Python [recount](recount.py) verifies the comparable counts from the stored journal and original text files.

## Evidence integrity

[Overlap audit](overlap.py) checks raw tokens, then replaces each encountered name with its first-mention slot. The stricter diagnostic compares sets of case-folded alphanumeric tokens after name replacement and punctuation removal. Remove a row when the maximum intersection divided by union with a training row reaches 0.80. The cutoff and filter are diagnostic, chosen after the tests. This screen can miss semantically related examples. A renamed Trac background sentence at zero-based index 57 had an identical canonical training form. The other 13 removed rows were selected by word overlap. All original results remain intact.

The first training attempt stopped when finite-precision addition placed a marginal outside the binary loss domain. The loss is now evaluated by summing compatible probability mass in log space. The initial development recount included the newly added fourth singleton in the seven-window denominator. An assertion stopped that run. It now counts only the three original singletons. A missing training-token utility import was repaired before the first fresh freeze. No failed scored trial was discarded.

The [inquiry audit](challenge.py) produces conditional distinguishing questions using model outputs alone. It records the questions before comparing with the written signed labels. It checks every triple of distinct satisfiable conjunctions on three binary operations, the fifteen nonempty subsets of receipt codes, current scope on restart and 6,360 changed contexts. Replies used in those algebra tests were simulated. The empty receipt code corresponds to withholding. A question asking whether even a perfect record would count is a decision about the criterion, independent of evidence that a record exists. The script cannot authenticate a person or establish that a real outcome would be feasible.

## Reproduce

Use Python 3.12 from this folder. The installed local dependencies include Mercurial 7.2.6 under vendor, Trac 1.6 with setuptools 80.10.2 under tracvendor, and Django 5.2.20 in the existing transfer environment. Trac issues a pkg_resources deprecation warning. The runner needs the existing encoder, Python packages, pinned weights and original study paths. If rebuilding from elsewhere, install the first two dependencies with the commands below.

~~~powershell
python -m pip install --only-binary=:all: --no-deps --target ./vendor mercurial==7.2.6
python -m pip install --only-binary=:all: --target ./tracvendor Trac==1.6 setuptools==80.10.2 jinja2==3.1.6 MarkupSafe==3.0.4
~~~

The fast audit runs without fitting. A valid recount of this blocked snapshot exits with status 2. Invalid or altered pinned inputs raise an error. This tool audits the recorded evidence only. It cannot independently award a new release. It also walks the inquiry journal backward and compares all 1,272 saved contexts and questions against the separate analysis. During audit development I initially compared the root event identity to the database file digest. They identify different objects. The final audit checks the event identity against the original handoff and the file digest separately against the original database.

~~~powershell
python -B quality.py
~~~

The following paths independently replay frozen inputs. The first command checks the previous 64 records, 240 selector trials, memory and goal trial. The native runners use temporary folders for repeated predictions.

~~~powershell
python -B recheck.py
python -B reproduce_hg.py --compact
python -B second.py --compact --recheck
python -B log_trial.py --compact --recheck
~~~

For a fresh copy of the experiment, run fit.py, train_effects.py, development.py, signed.py --compact and recheck.py before lock.py. Use bench_native.py --compact for the first native trial. Then run crossed.py and cross_effects.py, pin with second.py --compact --pin and run second.py --compact. The third freeze uses log_trial.py --compact --pin before log_trial.py --compact. New weights and numerical timings require a new experiment directory and new locks. Do not overwrite this trial to manufacture a passing result.

The advisory replay scripts integration.py and continuity.py both take --compact. Between them run recount.py, challenge.py, probabilities.py and overlap.py. The replay databases contain authored test messages and unconfirmed interpretations. The locks in [Mercurial](pinned.json), [Trac](cross-pinned.json) and [Django](log-pinned.json) detect local drift. They are not independent timestamp attestations.
