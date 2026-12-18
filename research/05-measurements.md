# Two local measurements

12 December 2026 · [Return to the five questions](04-five-questions.md)

## 1. Do names add information to behaviour?

[Analysis code](views.py) · [Saved output](views-results.txt) · [Input ordering](../fork_az/guided/proj2/common.py) · [Output encoding](../fork_az/guided/proj2/box.js)

We analysed saved traces for 5,407 JavaScript functions across 312 packages. For each pair in different packages we compared the first 16, 64 or 480 encoded results. Among pairs matching that prefix we checked exact equality of nonempty names and looked for any subsequent difference through column 2,486. The order was fixed by the original experiment. We ran no third-party package code.

| Matching prefix | Pairs with matching names | Later difference | Other pairs | Later difference |
|---|---:|---:|---:|---:|
| 16 | 403 | 399 | 39,469 | 39,458 |
| 64 | 191 | 187 | 7,585 | 7,574 |
| 480 | 38 | 34 | 767 | 756 |

After 480 matches, 4 of 38 same-name pairs still agreed at the end, compared with 11 of 767 other pairs. Matching names enriched the shortlist, yet 34 of 38 still separated. Requiring a matching name would have discarded 11 of the 15 pairs that continued to match. Even those 15 have no proof of equivalence from this analysis.

The first same-name mismatch in the script's sorted traversal is `capitalize` from @allurereport/core-api and @billdaddy/strkit. At zero-based index 482, the empty string, the stored outputs are `uundefined` and `s`. These decode to JavaScript undefined and an empty string. The analysis checks the original input order by reading literal strings from the archived pickle without executing it. The offset is specific to this dataset.

**Limits.** Many pairs share functions. Pairs are dependent and some packages may share source. Errors can map to a common marker and long outputs can be truncated or hashed. These are counts of encoded observations on prepared string inputs. There was no training, causal test, caller analysis or human assessment. The example reveals no bug on its own.

## 2. What does a million-entry index buy?

[Probe code](scale.py) · [Saved output](scale-results.txt)

We generated one million entries, each after the root drawing eight links to earlier entries with replacement. This deliberately gives early items many descendants. The root has padding links to itself. For four predetermined entries we compared direct reverse lookup with a full NumPy scan and asserted identical answers. We also traversed all reachable dependents, counting each once.

| Entry | Direct dependents | Indexed lookup | Full scan | Reachable dependents |
|---|---:|---:|---:|---:|
| 1 | 92 | 19.4 µs | 33.74 ms | 999,998 |
| 1,000 | 49 | 5.3 µs | 16.93 ms | 997,060 |
| 100,000 | 20 | 4.0 µs | 17.04 ms | 531,498 |
| 500,000 | 8 | 3.4 µs | 17.08 ms | 436 |

The forward links, reverse owners and reverse offsets use 32, 32 and 4 MB respectively, excluding temporary arrays, summaries, model weights, traversal sets and source data. The reverse index took about 1.51 seconds to construct locally. Timings are warm repeated medians of 101 indexed calls and seven scans. They cover direct lookup only. The first development run failed on entries with no later references. We corrected the index length and reran all four cases.

**Limits.** Synthetic graph, single machine, no concurrent writers, no learned links, no reasoning and no proof work. Reachability is an upper bound on potential revision for this graph. We have not measured parallel scaling or typical project behaviour. A useful next measurement would record how often a change stops at an unchanged guarantee on real projects.

## Reproduce from the workspace

Use Python 3 and NumPy for the second probe. Timing will vary. Neither script changes the experiment archive.

```powershell
python -X utf8 Forma-research/views.py
python Forma-research/scale.py
```
