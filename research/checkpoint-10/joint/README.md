# Can one question identify both a rule and its participants?

**Decision, 12 December 2026.** Close this exploratory round. Keep multiple possible rules and assignments available. Leave the question selection policy replaceable. Return to the [architecture plan](../../12-architecture.md). The [representation checkpoint](../README.md) remains open.

[Plan](plan.md) · [Code](joint.py) · [Output](results.txt) · [Case scores](results.json) · [Paths](traces.json)

A familiar comparison might mean that a is smaller than b, or that a is smaller than a multiple of b. We might also have a and b reversed. Can one observation help choose both the comparison and its inputs?

We replayed the same first 16 observations as [the previous archive experiment](../shared/blind/boundaries/attention/questions/loop/transfer/README.md). Each method kept the same 16 candidate rule families, with all input permutations and both output polarities. We supplied the candidate grammar and likelihood. The true rule could be absent. All three methods had 16 further binary observations and the same final probability calculation.

* Joint selection asks where all combinations disagree most. Every answer updates the weights of both rule and role assignments together.
* Staged selection asks eight questions that separate the rules on average, then eight that separate assignments within the current leading rule. It can revise the leader and retains all alternatives for prediction. This tests where to direct attention, not an irreversible commitment.
* Random selects from the same remaining inputs. The earlier full loop is an external reference using a different decoder, proposal generator and questioning strategy.

Mean squared probability error, averaged equally by owner or package. Lower is better.

| Reused tasks | Joint | Staged | Random | Earlier full loop |
|---|---:|---:|---:|---:|
| Test, 31 cases / 20 owners | .02913 | .02817 | .03138 | .02843 |
| Validation, 45 / 28 | .04370 | .04666 | .04804 | .04307 |
| Retrospective, 494 / 22 | .04268 | .04331 | .04601 | .03520 |

The primary joint minus staged difference was +.00096. The paired 95% resampling range was −.00135 to +.00357. All three ranges against staged included zero. Both leading rule and leading permutation changed in 16 of 31 test cases. Changing a belief is useful only if it improves the decision. In retrospective case 515, joint error was .483 compared with .313 for the earlier loop. On the larger set the earlier loop remains the practical reference.

After the shared first 16 observations, shortlisting took 2.35 ms per case and the remaining work averaged 3.08 ms joint versus 3.07 ms staged. This excludes index construction and the shared prefix. A repeated archive-size assertion was moved out of the timing loop. A repeat produced identical score and trace file hashes. The study is diagnostic and supplies no independent qualification evidence.

Run python -B joint.py from this folder using the parent transfer experiment's saved records and Python environment. No training or external download is required.
