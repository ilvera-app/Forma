# A memory that learns which results belong together

[Follow-up · Can Forma find the boundaries itself?](boundaries/README.md) Tests with hidden sources, overlapping explanations and selective evidence retrieval.

12 December 2026 · [Checkpoint 10](../../README.md) remains open

**The finding.** Every individual result in the first stress test was already familiar. The surprise was which results occurred together in one history. The first unrepresentable history taught the encoder one additional group. That group covered 52 later exceptions in the same stream and 57 in a second stream. Old codes kept their meaning.

## What was remembered

[Collection](collect.py) reads Python declarations as syntax. It turns a declaration and a selected argument into a shape, retaining counts, kinds and the target position. Names and values are synthetic. For each shape, 64 generated calls valid under the original signature go through Python's argument binder for eight variants. A call may fail, bind differently or keep its explicit argument mapping. We compare rename, delete, restrict to positional, move to keyword-only, swap with next, require arguments through target, insert a positional argument and require a new keyword. Some variants are no-ops or always fail. No function body runs. This says nothing about runtime equivalence.

The unit stored is **the joint histogram of all eight outcomes across 64 calls**. It supports any later average of a function of one call's eight outcomes. We lose call order, identity and links to the original arguments in this overview. Keep that evidence separately. The five bytes do not include the evidence, index, shared dictionary, code or working memory. An uncompressed two-bit per edit array uses 128 bytes and preserves more information.

For [evaluation case 0](eval.json), NetworkX's nx_pylab.py line 1606, the six pattern counts are 4, 6, 2, 16, 20 and 16 in ascending pattern order. The bytes a2 1d 7f 01 00 decode to exactly those patterns and counts. See [round-trip output](challenge.txt).

## Stage 1 · planned comparison

[Plan](plan.md) · [Frozen artifacts](frozen.txt) · [Encoder](memory.py) · [Evaluation](evaluate.py) · [Full results](results.txt)

We separated packages and signature shapes. The 2,677 development cases came from seven packages. The 938 evaluation cases came from 14 others. [Sample sizes](collect.txt) vary from 1 to 383 because we removed duplicate shapes in package order. All 27 observed joint outcomes were familiar to the encoder. Repeated evaluation after changing call style uses the same shapes.

The memory algorithms were frozen before generating 512 random three-edit truth tables and 128 artificial benefit and penalty settings. At 16 bytes, mean absolute probability error and decision regret, averaged equally over packages, were

| Method | Error | Regret | Exact histograms |
|---|---:|---:|---:|
| Eight sampled calls | .08957 | .02239 | 0.19% |
| Eight learned principal components | .05573 | .00686 | 0% |
| Most frequent patterns | .02149 | .00556 | 70.89% |
| Sparse base-three counts | .00968 | .00097 | 58.66% |
| Learned prefix code | .00071 | .00018 | 98.85% |

The paired 95% package resampling range for prefix minus base-three error was −.01221 to −.00588. At eight bytes the base-three method had lower regret. At 32 bytes several methods were exact. Principal components trained on 64, 512 and 2,677 cases shared the full alphabet. More data did not consistently help them. This tests one linear method. The prefix code uses a shared dictionary and a prior when truncated. The model sizes printed by the scorer are compact layout estimates, excluding interpreter overhead and fallback priors. Baselines simulate bit budgets, while the prefix encoder writes actual bytes.

## Stage 2 · exploratory result after seeing stage 1

[Family encoder](family.py) · [Freeze](family-frozen.txt) · [Challenge](challenge.py) · [Output](challenge.txt)

The learner groups the observed joint patterns by which ones co-occurred in a single history. It keeps maximal sets, removing any set contained in another. This produced 14 groups from 137 distinct sets. These are learned from examples. We supplied the grouping rule and a standard combinatorial encoding.

For a group of k patterns, the number of possible nonnegative counts summing to 64 is C(63+k,k−1). Give each group its own consecutive block of addresses. Rank the counts by placing k−1 dividers among 64 items. Decoding reverses the rank. Across all groups 743,731,127,126 slots suffice, fitting in 40 bits with room for growth. The compact dictionary costs 176 bytes shared across histories, counting a one-byte length and two bytes per pattern in each group. The JSON files are larger.

| Histories | Five-byte family misses | Five-byte generic misses | Eight-byte generic misses |
|---|---:|---:|---:|
| 938 evaluation | 0 | 533 | 0 |
| Same 938, changed calls | 0 | 461 | 0 |
| 1,500 generated shapes | 53 | 662 | 0 |
| 938 histories mixing two functions | 683 | 832 | 74 |

The generic rival knows the same 27-symbol alphabet and ranks sparse histograms first. Its compact alphabet costs 54 bytes. Every successful code was decoded and checked. Misses require extra evidence or a fallback. Wider family codes alone left the same unsupported groups. Training on 64, 512 and 2,677 shapes reduced family misses on the generated cases from 216 to 168 to 53. Mixing functions deliberately violates the single-function assumption and exposes an important weakness for project-wide memory.

## Stage 3 · learn at the first miss

[Update rule](adapt.py) · [Results](adapt.txt) · [Old dictionary](families.json) · [Expanded dictionary](expanded.json)

On an unsupported history the program appends its observed pattern set if the address range fits. It keeps all earlier block boundaries. On stream case 53 it added six patterns as a group for 13 shared bytes, bringing the dictionary to 189 bytes. All 1,500 stream codes decoded after the update. The 938 earlier evaluation codes stayed identical. A second seed with 1,500 disjoint generated shapes had 57 misses before the update and zero afterward, without further learning. Both streams use the same generator. The new group does not certify that every combination it can encode is physically possible.

**Architectural proposal.** Let each concept own several compact views with explicit scope, a way to signal missing information, and a route back to linked experience. Test next whether the machine can learn the boundary of an experience when unrelated histories are mixed. Compare against keeping per-function records and generic codes including shared storage, read costs and exact replay. The current unit of grouping was supplied by us. We have no independent evidence of learned intent, taste, new mathematical primitives or an advantage over LLMs.

To reproduce with the saved arrays, run python -B evaluate.py, python -B challenge.py and python -B adapt.py from this directory on Windows with Python 3.12, NumPy and psutil. The last script rewrites expanded.json. For new collection use a copy and run collect.py, freeze.py and family.py first. Installed package versions affect collection. The evaluation verifies saved hashes, so new collection needs its own frozen.txt from freeze.py.
