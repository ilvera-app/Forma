# How the learner constructs a candidate

We reused the [anonymous integer branch task](../checkpoint-08/protocol.md). The learner sees two to six numbered input slots. A probe costs one Boolean answer. The source and project names are hidden. The primary models begin with exactly the same eight queries. The four composition models rebuild explanations at 8, 16, 24 and 32 observations. Between rebuilds they ask where the weighted explanations most disagree.

## Human choices

We supplied the same atomic tests as the earlier library. Each slot can be compared with eight small constants. Pairs can be compared for order, equality, negative sum or positive product. We supplied negation, conjunction and a way to encode any Boolean operation on two bits. Tests have manually chosen costs favoring common checks such as equality to zero. This bias reflects our inspection of development conditions. Neither variable names nor source code enter fitting. There is no cross-task training.

Each candidate receives a loss of 3.2 times its mistakes on the purchased answers plus the sum of atom and composition costs. It may be flipped to predict the opposite answer. Among the best 768 candidates keep at most 96 different predictions on the 128 unlabeled probe points. Weight by exp(−loss). Because distinct formulas can have identical behavior on all probes, choosing one representative may discard a useful distinction. The prediction is a weighted vote. We also save the cheapest winning individual expression separately. Individual correctness and vote correctness are different metrics.

## Competing searches

- **Old** replays the prior fixed hypothesis library and its disagreement method.
- **Large fixed** enumerates inexpensive signed pairs and appends literals to selected pairs and triples. The set is independent of observed labels. Candidate scoring uses observations.
- **Large blind** draws signed expressions without seeing errors, weighted toward inexpensive atoms. It gets fresh pre-generated choices each round. It sees the same number of answers as all other methods.
- **Guided** starts from promising tests, keeps both polarities and ranks proposed next checks by their association with observed outcomes where the parent is true. When the parent is false, adding a conjunction cannot change its output. Repeated negation and conjunction also represent OR. The search makes chains up to four atomic tests. It can accept an intermediate that is imperfect on its own.
- **Fusion** also takes up to 32 promising partial expressions from each of the first three levels and pairs them. Each pair produces two bits. For each of 00, 01, 10 and 11 it learns the majority observed answer, with false on ties and unobserved entries. Discard tables ignoring either input. Penalize complexity and tables with two true entries. Learned tables compete against the simpler chains. A notation such as op0110 means output true exactly when the two input bits differ.
- **Chain replay** receives the fusion transcript and redoes only guided decoding at 16 and 32. It cannot change which probes were asked. This isolates effects of decoding conditional on the fusion queries. It is not a standalone querying policy.

## Development and freeze

All development tasks came from the already scored 2,022 previous conditions. On the first 200, guided composition reached 41 repeatably perfect tasks compared with 8 for old, 29 for the initial fixed control and 20 for blind. On a nested 120, adding tables reduced loss from .06041 to .05424 with 20 perfect for both. The initial comparison controls were faster. We expanded both controls again using an 18-task timing trial. The actual held-out timing determines whether the final cost comparison is reasonable. A proposal count is a count of scored expressions including duplicates and, for fusion, attempted tables. It does not count every elementary operation. Search time includes inference and forecasting. Controls can cache label-independent proposals by dimension and probe pool.

[Initial development](dev-first.txt) · [Second comparison](dev-second.txt) · [Timing trial](dev-times.txt) · [Frozen qualification protocol](plan.md)

The original development runs used successive code versions. The preserved model_v1.py and dev_v1.py are the first version. upgrade.py generates the second model and its development driver in a scratch copy. model_v2.py preserves that version. The final model.py uses larger controls. Do not regenerate development variants in the sealed directory.

## Independence and checking

The previous benchmark held out one fifth of owner hashes before behavioral screening. We used its screening assignments for overlap removal. Matching truth vectors and exact complements at the same dimension were removed against previous development tasks and within the reserve. New queries and scoring assignments exclude every prior screening, probe and scoring row at that dimension. These owners come from the same upstream CodeSearchNet snapshot. This is an internal held-out test. It cannot rule out all related projects, semantic equivalents or dependencies between authors.

The harness hashes the methods, partition, scorer, prior corpus and plan before opening reserved outcomes. It saves transcripts and forecasts before generating scoring outcomes. The run is auditable locally. It is not a security boundary or externally administered benchmark. The reserved owners have now been used and must be treated as development data for future changes.
