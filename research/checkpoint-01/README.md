# Forma · Checkpoint 01

12 December 2026 · [Mathematical definition](math.md) · [Plan before scoring](plan.md) · [Research index](../README.md)

**Decision proposed for discussion.** Keep versioned evidence, revisable numerical views and simultaneous updates as the working foundation. Leave open how thoughts communicate. This test did not establish a need for a general graph of learned messages, a single universal vector, or repeated rounds at every level.

## The smallest working example

A thought about a function contains references to what happened in 16 calls and a 16-number summary learned from them. One reader asks whether future outputs will be equal. Another asks whether an output will be a string. Each call sends information to other calls with identical observed outputs. We supplied the equality test, training questions, pooling, losses and update mechanism. The model learned weights and numerical features.

This is a way to challenge an architecture. It does not show general reasoning, continuous self-improvement, proof discovery or a speed advantage over language models. No new cognitive regions were introduced.

## 1. Which form of interaction helped?

[Training code](learn.py) · [Initial results](learn-results.txt) · [Follow-up controls](controls.py) · [Control results](control-results.txt)

The PROJ2 archive contains 5,407 JavaScript functions. We trained on 3,442, monitored 885 separately and tested on 1,037 from 64 other packages after excluding 43 duplicate histories. We have used this test population before. Similar source may remain. Each function has the same 16 visible input positions and 128 hidden pairs from a different part of the archive. We predict agreement of the encoded outputs and string status of the first output in each pair. The code only reads archived results. Output encoding can conflate errors or truncate values.

Scores are mean squared probability errors. Lower is better. We average within a package, then across packages, then across the two question families. Neural scores average three seeds. These are errors, not percentages of wrong answers.

| Candidate | Agreement | String | Combined |
|---|---:|---:|---:|
| Training averages | 0.20562 | 0.24802 | 0.22682 |
| Local observations, zero rounds | 0.09414 | 0.10990 | 0.10202 |
| Every node sends to every other node | 0.09173 | 0.11308 | 0.10241 |
| One round on equality links | 0.04793 | 0.08965 | 0.06879 |
| Three rounds on equality links | 0.04884 | 0.08784 | 0.06834 |
| Two independent eight-number views | 0.04350 | 0.08589 | 0.06470 |
| Equality links without byte content | 0.04577 | 0.21310 | 0.12943 |
| Test links shuffled between functions | 0.33870 | 0.15331 | 0.24601 |
| Linear reader on 120 equality bits | 0.02972 | 0.20900 | 0.11936 |
| Linear reader on bits and pooled bytes | 0.02941 | 0.13482 | 0.08211 |
| Two supplied rates, including string metadata | 0.04610 | 0.00591 | 0.02600 |

One round reduced combined loss by 32.6% relative to the local model, but it had access to extra information. The advantage over local was 0.03323 with paired 95% package resampling interval [0.02031, 0.05136]. Three rounds minus one was −0.00046 [−0.00260, 0.00167]. Split minus shared was −0.00409 [−0.00998, 0.00069]. These latter intervals include zero. Our local model has 4,880 parameters, one round has 5,408 and split has 3,104. We matched pooled width, not parameter count. All models used 400 training steps. We resampled packages 10,000 times, conditional on this dataset and the fitted models.

### The follow-up that changed the interpretation

The one-round formula divides by 15. It therefore exposes how many other outputs matched. We reran the same model with weaker messages, using the same seeds. The one-round reference repeated to the displayed precision.

| Post hoc variation | Combined error | What was available |
|---|---:|---|
| Actual neighbours | 0.068790 | Their individual states |
| Own state multiplied by fraction of matches | 0.068814 | No other node's state |
| Uniform broadcast scaled by fraction of matches | 0.068963 | No identity of matching neighbours |
| Links from equality of lossy byte histograms | 0.069239 | Approximate relationships |
| Flat neural network | 0.067572 | Pairwise bits and mean histogram |
| Linear reader with explicit string rate added | 0.017776 | Additional human-supplied metadata |

The own-state control differs from true messages by just 0.000024 [−0.000283, 0.000261]. The graph still supplies a match count, computed from the exact records. This control removes the need to identify *which* neighbours matched when updating the vector. The flat neural network was also competitive. Shuffling demonstrated reliance on supplied relationships, not that meaningful reasoning emerged.

A simple reader with explicit metadata was strongest. We gave it almost exactly the distinction used by the second task. This is a useful engineering option where the information exists. Credit the designer for it. The raw tags were removed from the neural histogram input, but the equality relation still compares encoded results including tags. The two tasks are deliberately narrow.

## 2. Can exact evidence and a changing vector coexist?

[Record and update tests](mechanics.py) · [Results](mechanics-results.txt) · [Integration test](revision.py) · [Integration results](revision-results.txt)

The small transaction prototype rejected conflicting writers, direct read/write conflicts, stale revisions and a proposed imagined fact in the observed branch. A change to an observation invalidated its dependent decision while preserving an unrelated record. Six orders of one compatible batch gave identical final records. For one random numerical graph, reversing the update order changed no snapshot result. In-place updates differed by as much as 0.127866. These are examples, not a general concurrency proof.

**Post hoc integration.** We hid one call in each test function, then restored that call from the archive. The record system marked affected nodes stale. We recomputed those one-round states and adjusted the pooled vector. Across 1,037 restorations, 5,409 of 16,592 nodes were recomputed (32.6%). The median was one out of 16, the worst case all 16. The largest absolute difference from a full rebuild was 0.000000209. Of 265,472 output numbers, 74,323 differed at the bit level. All were within 0.000001.

This is numerical agreement within a tolerance. It would be unsafe to let a numerical approximation certify an exact claim. The test scans adjacency rows to find changed links, uses one learned seed and fixed weights, and only restores observations. The record system stores presence and adjacency while the tensors carry the numeric evidence. The test does not show a wall-clock saving, arbitrary edit support or a proof of correctness.

## 3. What did scale cost?

The CPU prototype ran a synchronous numerical round over one million synthetic 16-number states with eight random links each in a median 1.125 seconds over three timed passes after warmup. The input, output and link arrays alone used 160 MB. The different 168 MB layout estimate in [the mathematics](math.md) covers a packed record with versioned links and one state, not the two-buffer benchmark. Neither includes the complete evidence store. This timing excludes learning, link discovery, proof checks and transactions. The experiment is large enough to caution against updating the whole world for every local question.

## 4. Next test that could change the decision

Use real call chains where the same number of dependencies leads to different outcomes depending on which call reads which result. Match cases on local data and degree. Hold out project families. Keep the own-state count and flat baselines, plus a model given exact program dependencies. Compare to a version that must infer useful links. Change one dependency while preserving counts. Require correct downstream predictions and measure revision cost against a full rebuild.

If the graph still cannot beat a count with identities hidden, defer general message passing. If it wins only with human-supplied dependencies, use those as an engineering input and separately investigate discovery. If independent views continue to help, keep one shared evidence store with several learned views. This is a checkpoint, not a final architecture.

## Reproduction

Run from the workspace with Python, NumPy and CPU PyTorch. Paths are relative to the scripts. No packages from the archive are executed.

```powershell
python -B Forma-research/checkpoint-01/learn.py
python -B Forma-research/checkpoint-01/controls.py
python -B Forma-research/checkpoint-01/mechanics.py
python -B Forma-research/checkpoint-01/revision.py
```
