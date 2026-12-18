# Chapter 4 · Large combinations and hidden causes

13 December 2026 · [Frozen cases](protocol.md) · [Run log](results.txt) · [All discovered sets](runs.json) · [Two indistinguishable histories](witness.json) · [Memory snapshot](interaction.sqlite)

**Decision.** Keep combinations as sets of conditions that must hold together. Keep a separate answer for whether other causes have been ruled out. The original search identified 2 and missed the interaction between 5 and 45. The [new search](search.py) recovered both in 34 calls. The original result and its correction survived restart.

## How the search works

Start with a working baseline. Remove inputs until there is a failure, then restore entire blocks while leaving the rest of the failure in place. If restoring a block repairs the system, divide that block and try smaller restorations. This keeps partners of an interaction present during the test. An isolated group must fail on its own and stop failing when any single member is restored.

First look for further groups outside all known groups. Then look for overlapping causes by restoring one member of each known group in every possible way. Every unseen minimal cause must fit in at least one of the resulting regions. If a region passes even with all its remaining inputs removed, it contains no failure **provided further removals can never repair a failure**. Stable binary answers and this assumption are supplied for the controlled trials. The search cannot establish them from sparse observations. Unknown observations or budget limits prevent closure.

## Results

All 19 ordinary cases returned exactly the reference groups and closed coverage under that assumption. In 12 small cases, the resulting predictions agreed with the fixture on all 786,432 input subsets. The other cases used known reference groups plus separate checks of each group and every single-member restoration.

| Inputs | Minimal failures | Block search calls | Single-input deletion calls | Extra validation calls for block search |
|---:|---|---:|---:|---:|
| 64 | Original singleton and pair | 34 | 128 incomplete | 5 |
| 65,536 | Singleton and hidden group of 4,096 | 32,311 | 65,536 incomplete | 4,099 |
| 262,144 | One group of 512 | 7,796 | 65,536 incomplete | 513 |
| 4,096 | All inputs together | 11,777 | 7,172 | 4,097 |
| 4,096 | Three groups of eight sharing four inputs | 498 | 4,096 incomplete | 27 |
| 4,096 | Three disjoint groups of eight | 860 | 4,096 incomplete | 27 |
| 1,024 | One base and 256 interchangeable Jinja providers | 1,339 | 2,307 | 259 |

The linear baseline won when every input was necessary. The Jinja fixture performs real template lookup and rendering with a fresh loader per observation. Its search took 1.79 seconds. The other cases use cheap simulated feedback. Each call may change thousands of fields. Times in the log cover search only. The method would be expensive if every observation needed a full build or a human answer.

## Why finding every known cause can still leave uncertainty

Eight disjoint pairs closed in 381 calls. With 20 disjoint pairs the search found all 20 but exhausted 2,048 calls. Consider a possible extra failure that needs precisely one member from each pair. There are 2^20 such candidates. A test containing both members of any pair fails already. A passing test can exclude at most one candidate. Only 1,620 were excluded.

In a [post-trial challenge](witness.py) we added one of the remaining 1,046,956 possible causes. Both systems gave identical answers to the same 2,048 interventions. One additional targeted intervention made the original system pass and the modified system fail. This construction demonstrates the limit of observing outcomes alone. The extra cause was designed after the run. It is not a held-out discovery.

The 32-call test stopped before finding a 128-way cause. Missing feedback stopped search on call three. In a system where an extra removal restored success, the method found no cause and withheld completeness. This is a genuine gap for programs with compensating behavior.

## Boundary and next step

[Source analysis results](structure/README.md). The follow-up distinguished both histories with their Boolean source available. It also exposed a compensating change and withheld closure.

No learned interpretation of intent or permission to act follows. The next design question is whether verified program structure can rule out cross-component interactions cheaply. Compare genuinely independent components with a hidden shared dependency. If the independence evidence is incomplete, retain open coverage. Keep the paired histories above as a regression.

Run the following from this folder using the existing Chapter 2 environment. The second command extends a copy of the Chapter 4 history.

```powershell
../../perception/project/field/env/Scripts/python -B run.py
../../perception/project/field/env/Scripts/python -B witness.py
```
