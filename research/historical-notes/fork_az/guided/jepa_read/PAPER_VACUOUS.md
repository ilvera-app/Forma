# Paper 2 (critique): Same-State Pairs Make One JEPA Proof of the PRH Vacuous

- Author: Xin Li (Shenzhen University of Advanced Technology). arXiv 2611.16182v1, 12 Nov 2026. 14 pages. "A Correction and a Gauge Ledger". The author states an AI writing assistant was used.
- Local copy: pdf/vacuous.pdf, text: vacuous.txt (read in full).

## 1. The main point in plain words
- Paper 1's motivating picture is "two observations of ONE scene". In paper 1's own idealized model, every observation determines its world state. So two views of one scene are two renderings of the SAME state: z = z'.
- If every positive pair joins a state only to ITSELF, the positive-pair graph has no edges between different states. Its kernel is the identity matrix: every eigenvalue is 1, there is NO spectral gap.
- Then EVERY centered, whitened function of the state is a perfect minimizer (loss 0). Two trained encoders can be completely different (orthogonal), not "equal up to a rotation".
- Example: 60 states, k = 8 dimensions: the set of perfect solutions has dimension 436; one rotation family has only 28.
- So, in that same-state case, the uniqueness premise of Theorem 1 can never hold, and the theorem says nothing ("vacuous").

## 2. Which parts of paper 1 survive
| paper 1 result | status |
|---|---|
| Theorem 1 (shared representation up to one rotation) | premise empty in the same-state case; experiments also break the injective premise (a caption sees only part of an image) |
| Theorem 2 (kernel mismatch bound) | needs a gap: no gap in the same-state case |
| Theorem 3 (nuisance costs alignment) | SURVIVES (needs no gap), but it is only a lower bound on error; at perfect scene-explained fraction the bound is 0 and certifies nothing |
| Theorem 4, Proposition 3(i) | need a gap: lose their premise in the same-state case |
| Proposition 2 (k pairs fix the rotation) | refined: pairs fix only RELATIVE frames; one global rotation always remains |

## 3. What would make the representation identifiable (the "gauge ledger")
- Two separate ambiguities ("gauges"): a continuous rotation, and a discrete ordering (permutation) of coordinates.
- Paired samples of full rank k fix the relative rotation (not a global one).
- Fixing the order needs extra meaning: anchors (known values), component "fingerprints" (shape statistics), sparse constraints, or calibrated noise that depends on the state.
- The JEPA objective alone supplies none of these.

## 4. What the critique does NOT say
- It does not say the experiments are wrong. The ordering "good views > bad views > next-token" remains evidence that the CHOICE of positive pairs matters.
- It marks two numbers as data-limited: the scaling-law exponent fit and the single-checkpoint 42x comparison (it mixes repeated data and sample definitions).
- If real views give a pair kernel that is NOT the identity (pairs that join DIFFERENT but related states), the objection does not apply.

## 5. What it means for our project (main session reading, PROPOSAL)
- If we pair only "two programs with exactly the same behaviour", our kernel is the identity on behaviours. The model can learn to tell behaviours apart and to ignore syntax (Theorem 3 still holds), but it gets NO structure BETWEEN different behaviours: "sort ascending" and "sort descending" would be as far apart as "sort" and "count". That gives no transfer to new tasks, which is exactly our gap (dedup worse than random).
- For transfer we need positives that ALSO join DIFFERENT but RELATED behaviours (a real world kernel with a spectral gap): e.g. tasks one relation apart (order flipped, k changed, one relation added), a task and its sub-task, a program and the program with one concept swapped.
- So the two papers together give a concrete recipe: (1) same-behaviour pairs to remove syntax (the nuisance); (2) related-behaviour pairs to give the space its structure (the kernel); (3) measure the spectral gap of the induced kernel to check that the solution is unique; (4) a few anchors to fix the frame if needed.
