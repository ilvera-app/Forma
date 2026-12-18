# How Forma could change its own way of thinking

12 December 2026 · Research proposal and exploratory experiment · [Design agreement](01-vision.md) · [Code](compatibility.py) · [First run](compatibility-results.txt) · [Follow-up](compatibility-followup.txt)

**Recommendation.** Keep one shared world with stable references to experiences, actions, versions and commitments. Let Forma invent several internal ways of representing that world. Test whether a new representation can serve a particular decision before entrusting that decision to it. An improvement for one region may coexist with a better older representation for another.

## The mathematical limit

Let E encode an experience x. Let F(x) be what another region needs to know. A reader D that answers from E alone must satisfy

    D(E(x)) = F(x)

Such a reader exists on the domain exactly when every pair that E collapses to the same code has the same required answer. Necessity follows because a single input to D cannot have two answers. For sufficiency, assign each occupied code the common answer of its members. This is an existence result. Finding the reader efficiently and generalising beyond known examples are separate problems.

For an exact old-to-new translator, take F to be the new encoding. For a transfer of an old skill, take F to be the skill's required answer and E to be the new representation. The two directions have different requirements. If only a preference order matters, test the order under the relevant circumstances. If a promise is exact, average retrieval accuracy cannot certify it.

A split is especially revealing. Suppose two old cases had identical stored outputs. Later we learn to distinguish empty text from missing data. No translator of those identical outputs alone can tell which case was which. Evidence such as versioned source, an identity that links to a trace, a fresh execution or a witness can supply the missing distinction. An identity without a way to resolve it cannot answer a new question.

A merge may be legitimate for one purpose. A screen can display both values as blank. Saving the field may still need the old distinction. An overview can merge them while the evidence remains available.

## What prior work supports

- **Changing codes can coexist with stable functions.** [Rule and colleagues](https://pubmed.ncbi.nlm.nih.gov/32660692/) studied mouse parietal cortex and the ability to read out behavioural variables as activity patterns changed. This motivates measuring what downstream regions can still do. The experiments do not establish how to build a self-redesigning machine.
- **Shared experiences can connect encodings.** [Relative representations](https://arxiv.org/abs/2209.15430) use similarities to common examples. If every vector and every reference example undergo the same orthogonal rotation, their angles stay fixed. More general changes can alter those angles.
- **Test communication by performing a task.** [Model stitching](https://arxiv.org/abs/2106.07682) joins parts of frozen networks through a small trainable mapping. A powerful mapping can do the task itself. Limit its capacity, charge its training cost and compare with shuffled pairings and a reader trained without the new representation.
- **Prepare for future questions.** [Backward-compatible learning](https://openaccess.thecvf.com/content_CVPR_2020/papers/Shen_Towards_Backward-Compatible_Representation_Learning_CVPR_2020_paper.pdf) trains new embeddings to work with old ones. [Forward-compatible training](https://arxiv.org/abs/2112.02805) stores additional information to assist later updates. Both concern visual retrieval. Preserving every old coordinate can constrain improvement. Keeping extra evidence costs memory.
- **Measure the capacity to keep learning.** [Maintaining Plasticity in Deep Continual Learning](https://arxiv.org/abs/2306.13812) reports loss of learning capacity under continued training in its settings. Retaining past skills alone is an incomplete evaluation.
- **Forma has seen a related failure.** [F1](../f1/REPORT.md) reported that an 84-feature block was zero during training on old examples but nonzero when used later. Changing the input restored old performance. The [JEPA sorting experiment](../fork_az/guided/jepa1c/REPORT.md) also reported that recorded behaviour outperformed its learned summary for retrieval. These are previous reports, not reruns.

## New experiment · Can one region still recognise another region's memories?

We reused saved results from 5,407 JavaScript functions across 312 packages. No external package code was executed. Each function has 2,486 encoded outputs in a fixed order. The question is whether an old vector can find the corresponding new vector among 1,011 options. The matching identity is withheld from the lookup. A production memory should retain that identity. Hiding it here isolates the information carried by the vectors.

| Change to the representation | Direct match | Match after a fitted linear map with offset | Correct item within ten candidates after mapping |
|---|---:|---:|---:|
| Rotate the same 32 coordinates | 1 | 1,011 | 1,011 |
| Refit the 32 dimensions on other packages, same 480 observations | 36 | 996 | 1,011 |
| Refit on other packages and use all 2,486 observations | 2 | 76 | 281 |

Counts out of 1,011. The displayed mapping uses 1,024 paired reference examples. The shortlist check was added after the initial results. The repeat reproduced every initial count. The richer representation also reached only 499 correct items within 50 candidates. It may still be useful for other tasks. This does not measure whether more observations made the encoder better.

**Important distinction.** The poor result in the last row could come from the sketch, compression, linear mapping, different evidence or a combination of these. It does not show that no translator can work. Separately, across the full corpus, 148 groups containing 381 functions had identical first 480 outputs but split on later observations. For those groups, the earlier outputs alone genuinely cannot determine every later answer. These ambiguous groups were excluded from the retrieval table.

### Method and controls

- Partition packages by SHA-256 modulo five. Fit A on folds 1–2 (1,835 functions), B on 3–4 (2,492 functions). Evaluate on fold 0, restricting evaluation and reference examples to functions with unique 480-output sequences across the archive. Filtering uses the archive as a whole. Shared code across packages is possible. This is a retrospective, deliberately easier identity test.
- Assign an arbitrary seeded random scalar to each distinct recorded output. Mix columns through a fixed random projection into 128 features. Fit principal component analysis separately and keep the top 32 dimensions. These are deliberately simple encoders, not neural agents. The random mapping is shared across versions. It does not encode the semantics of output values.
- Use 64, 256 or 1,024 paired non-test examples. The 1,024-example affine fit solves least squares with an offset. Retrieval uses the highest cosine similarity. With 64 examples the respective counts were 1,011, 931 and 29. With 256 they were 1,011, 992 and 81. More reference cases do not guarantee improvement.
- For 1,024 examples, an orthogonal alignment gave 1,011, 884 and 109. Comparing cosine profiles to reference cases gave 1,011, 71 and 9. Shuffled affine pairings gave 1, 3 and 0. Comparing each new code with itself recovered every item, a lookup sanity check. Reusing the richer basis with only the first 480 observations and omitting later contributions gave 49 in the follow-up.
- One fixed seed and one split. No significance claim. Reference examples may also have contributed to fitting the encoders. Output encoding has [known limits](05-measurements.md). The experiment tests identity lookup only. It demonstrates neither autonomous invention nor preservation of reasoning, preferences or proofs.

Run `python Forma-research/compatibility.py` from the workspace with NumPy installed. The execution reads the original PROJ2 files. Different numerical libraries may choose different signs for principal axes, especially affecting direct matches.

## An update process to test

1. **Branch.** Freeze a world snapshot and keep the old reader available. A candidate may change axes, dimensionality, grouping or the computation that answers a question.
2. **Compare.** Give the same episodes to old and new regions. Keep references to versions, branch origin, evidence and assumptions. Use known counterexamples, rare cases and separate unfamiliar projects.
3. **Distinguish improvement from forgetting.** Test old decisions whose requirements still hold. Separately test cases where old beliefs were wrong and should change. Require a source for the change. Preserving an old error should count against the update.
4. **Choose per use.** For approximate retrieval, try a cheap map and verify shortlisted records. For a new distinction, return to evidence. If it is gone, leave the question open. For a hard guarantee, recheck the relevant proof or justification under its current assumptions.
5. **Keep the useful views.** A new view may coexist with an old one. Track its cost in storage, translation, learning and use. Retire a reader only when its required decisions and historical records remain usable. Avoid repeatedly translating a lossy copy.
6. **Test sustained development.** Across successive updates, measure old skill retention, correction of past mistakes, new capability, time, memory and the cost of adaptation. Include an unchanged representation with equal practice and a simple exact index. If a human supplies the new distinction or implementation, credit the human.

## What to investigate next

Take an existing downstream reader that predicts consequences for real callers. Freeze it. Let a candidate representation learn a new distinction on separate projects. Ask whether the reader still works, whether a second reader benefits from the new distinction, and whether reusing a stable reference plus exact evidence beats both. Give all systems the same observations and compute budget. If the learned view only finds the original item, a stable ID already does that cheaply.

The decision for us is what has to remain intelligible across generations. My recommendation is to preserve the ability to revisit evidence, check commitments and reconstruct why a decision was made. Leave the machine free to change the concepts and coordinates it uses to reach the next decision.
