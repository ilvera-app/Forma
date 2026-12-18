# How to audit the independent screen

## Source and independence

The source is the [CodeSearchNet project](https://github.com/github/CodeSearchNet), using the [pinned Python data file](https://huggingface.co/datasets/code-search-net/code_search_net/tree/bd0cf261e357a3eb5c8fba490d23ec1a1cd59555/python). This is our own behavior benchmark. It is unrelated to the original code retrieval score. The upstream file is named train. Forma used it as a new source for evaluation alone. No previous model weights, language model, learned sampling policy or within-corpus tuning enter the experiment.

The collector checked the 521,785,752-byte source against SHA-256 ad9e3a4ab10c2c1d8926d2b26ca2bfcc3aadda1477ba29a933391f93806b9fed. It streamed data in memory and parsed functions as syntax. It never executed repository code. The local templates retain source URLs, relative line numbers and anonymous operations. The exact upstream file is unnecessary for normal reproduction.

1. Extract if conditions, conditional expressions, assertions and while conditions. Identify repeated names, attributes, subscripts and calls by syntax within a condition. Replace them with numbered slots. For instance a check involving an array length and an index can become a comparison between two integers. Calls are treated as opaque values. Python names, strings and repository identity are unavailable to predictors.
2. Keep supported comparisons, Boolean combinations, small integer constants and a limited set of numeric operations. Canonically rename slots in traversal order. Retain the first copy per normalized expression. Reserve owners whose lowercase name hash is zero modulo five. The reserve went through initial parsing and syntax deduplication but no screening, probing or scoring. Owners can share lineage. First-copy selection can remove shared templates across the split.
3. Drop owner or repository names exactly matching the 358 lowercase package and scope tokens from prior checkpoint outputs. Keep two to six slots. Exclude unsupported division cases. This is a conservative name check in addition to switching language and source. It cannot certify independence from every historical file or outside corpus.
4. Generate integer assignments per dimension. Each coordinate has a 30% chance of being drawn from [−1, 0, 0, 1, 2] and otherwise comes from the integers −48 through 48. Reject duplicates across the 1,024 screening assignments, two 128-point probe pools and the 512 scoring rows. Use a single deterministic grid per dimension. No score input can be queried.
5. Require both outcomes on at least 5% of the screening grid. Drop matching screening signatures and their complements within the same dimension. This cannot catch every equivalent condition. The difficult band requires at least 25% of both outcomes. It measures balance, not program complexity.

The first extraction yielded 9,201 distinct templates. Counts after filtering are in [counts.txt](counts.txt). The 504 reserve owners include owners whose templates may fail later eligibility. They are not 504 guaranteed additional tasks.

## Fixed inference and self-directed probes

The target condition is hidden. The student gets the input dimension and a menu of unlabeled probe points. The fixed library produces possible answers from integer thresholds, equality, comparisons between coordinates, simple arithmetic relationships, random conjunctions and complements. It has no access to the extracted syntax. The same deterministic generator is used at every site of the same dimension. A hypothesis is a possible truth table. Repeated library entries get repeated prior mass. Humans supplied this entire family of operations.

A fresh task starts with uniform hypothesis weights. A matching answer multiplies weight by 0.94 and a mismatch by 0.06, followed by normalization. The oracle itself is deterministic. The artificial noise allows the library to be wrong without eliminating every hypothesis. Forecasts are weighted votes. There is no parameter training across tasks. Within each task the learner necessarily sees its own probe answers. A passive tree comparator fits eight randomized trees locally using only the purchased examples. This is a test of adaptation at a fixed budget. It is not zero-observation inference.

All methods start with the first two randomly ordered rows. Passive random continues in that order. Raw coverage repeatedly picks the point most distant from its nearest observation. Hypothesis coverage does the same on the library's prediction vectors. Uncertainty maximizes p(1−p) for a candidate with weighted vote p.

The proposed strategy estimates how much a question could change beliefs elsewhere. Let H(x) be the binary response of a random hypothesis drawn under current weights. A noisy observation at x has probability q = .06 + .88 p. For another point z the expected decrease in posterior variance of H(z) is

    .88² × Cov(H(z), H(x))² / (q × (1 − q)).

For a binary observation the conditional mean takes only two values, so its variance equals the squared covariance with the observation divided by that observation's variance. Apply the law of total variance. The sampler sums this quantity over a rotating panel of 32 unasked points, allowing the candidate itself, and omits the common .88² factor. This is exact under the stated model for the chosen panel. It supplies no guarantee under model mismatch or on unseen inputs.

## Separation and reproduction

[Plan](plan.md) · [Frozen hashes](freeze.json) · [Prediction hashes](sealed.json) · [Transcripts](transcripts.jsonl)

The plan preceded oracle evaluation. Tasks and eligibility counts were available when the methods were implemented. Source, plans, manifests, probe responses, methods and scorer were hashed before selection. The sampler receives a one-query callback. The evaluator stores full transcripts and materializes forecasts before score labels are generated. File boundaries are auditable conventions on a shared machine, not external access controls. No third-party judge certified this benchmark.

Use Python, NumPy, scikit-learn and psutil. Reproduce in a copy to preserve the original logs and hashes. The standard path uses the saved manifest and probe file. The prediction binary is reproducible and disposable.

~~~powershell
python -B run.py
python -B score.py
python -B audit.py
~~~

For full reconstruction only, run npm ci with scripts disabled, then python -B extract.py and python -B bench.py before those three commands. The Windows extractor uses Node, curl.exe and the pinned hyparquet dependency. Eligibility checks need the historical checkpoint files. Numeric libraries, Python and scikit-learn versions can affect tie breaks and exact binary hashes.
