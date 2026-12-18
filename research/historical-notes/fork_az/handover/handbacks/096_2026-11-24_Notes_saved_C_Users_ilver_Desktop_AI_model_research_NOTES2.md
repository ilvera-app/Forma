time: 2026-11-24T08:43:52.551Z
source: agent-a66e95bc4c105a166.jsonl
(helper output, saved verbatim; not owner text)

Notes saved: C:\Users\ilver\Desktop\AI\model\research\NOTES2.md. I did not open MODEL.md (I read NOTES.md only). All findings come from search snippets and abstracts, not full papers. "UNVERIFIED" marks what I could not confirm.

1. Subgoals and sketches (SEEN)
- ExeDec (ICLR 2024): one net predicts the next program state as a subgoal, a second net writes the step that reaches it, and the program is run after each step inside a beam search. It gives 2x-4x better compositional generalization. A 2025 follow-up says its explicit decomposition helps most on length generalization and concept composition. Copy: make the child spec "the state after this part", and for loops "the accumulator after each iteration".
- CodeS (2024) and RPG/ZeroRepo (2025, ICLR 2026): both plan first (repo layout and signatures, or a capability graph with data-flow edges), then fill bodies, with tests in ZeroRepo. I did not see their numbers. Copy: sketches without bodies, and a graph plan.
- AlphaGeometry (Nature, Jan 2024): the net proposes only the rare creative step, about 9% of proofs. Exact code does all routine deduction. It trained on about 100M synthetic examples and no human data. Copy: the thinker proposes only the hard choice, such as the loop shape.
- DeepSeek-Prover-V2, HTPS, AlphaProof and Seed-Prover are already in NOTES.md.

2. Fold, recursion and loop bodies
- Origami (2024): it fixes the loop shape as a recursion scheme (fold is one of four) and searches only the small pieces. It uses genetic programming, not a neural net. Copy: loop templates with holes, so a big child becomes small children.
- LambdaBeam (2023): neural-guided search over lambdas and higher-order functions. Copy: treat a lambda as an executable value.
- DreamCoder and Stitch: both recover map, fold, filter and unfold. Stitch does it with under 2% of the compute. Copy: put them in the library with proved laws.
- lambda2 (PLDI 2015): it searches over map and fold. UNVERIFIED from memory: it derives per-element examples for the loop body from the whole-loop examples. Copy: that derivation gives the body child a small checkable spec for free. Read the paper before using it.
- Burst got only 11.3% on an OCaml education set, below plain LLMs. I did not see the Myth or Synquid papers.
- I found no learned fold-synthesis system. UNVERIFIED that none exists.

3. Training data for decompositions
- Hindsight Hierarchies (arXiv 2610.12168): one backbone with solver, foresight and hindsight roles. Hindsight rebuilds the hierarchy from a known solution, and foresight learns to predict it. I did not see its numbers.
- Minimo (Poesia et al, 2407.00695) and CodeIt (59/400 ARC eval): both relabel failed attempts as successes with the goal they actually reached.
- AlphaGeometry: random premises plus an exact engine gives free exact (spec, parts) pairs.
- BatCoder (2602.02554): code to doc to code, trained on unlabeled code. A 2026 paper (2604.10392) says real code rarely has formal specs, so specs must be mined.
- Our own finding (more real data is the strongest lever) matches Polu 2022 and HTPS.

4. Curricula
- Polu 2022 (expert iteration): a pool with mixed difficulty makes its own curriculum.
- LeanAgent (ICLR 2025): difficulty is exp(proof steps), with 3 stages cut at the 33rd and 67th percentiles. Its benefit is argued, not shown.
- I found no direct measurement of learned-search success against problem size. We should measure our own.

The 5 next steps, each with a test and a pass line
1. Loop templates with holes (map, filter, fold), with the body spec derived per element from the whole-loop examples.
   - Test: on the held-out big programs that failed, check whether a template plus derived body spec builds the body.
   - Pass: loop-heavy big builds go from about 25% to 40% or more, and 10 hand-checked examples are right.
2. A next-state subgoal head, as in ExeDec, used as the child spec.
   - Test: train with and without the head on the same data.
   - Pass: exact-composition rate of children up 10 points on big programs, with no drop on small ones.
3. Hindsight mining of real functions that contain loops, with failed builds relabelled to the spec they really meet.
   - Test: add 1x versus 2x of this data.
   - Pass: the held-out big-build rate keeps rising from 1x to 2x, and the toy-to-real gap shrinks.
4. Free exact composites: randomly compose small proven concepts, loops included, and train the cut model on them.
   - Test: 50% composites plus 50% real data versus real data only, evaluated on REAL held-out programs.
   - Pass: the real held-out rate is no lower, and it beats the old toy data. If it only helps toy tests, drop it.
5. A size curve with an exp(size) curriculum plus expert iteration with a mixed-size pool.
   - Test: build rate per size bucket before and after 3 rounds.
   - Pass: the largest bucket gains 10 points or more and the curve is flatter. Look at 10 solved big ones to check they are not trivial cuts.

Risks:
- lambda2's body-spec derivation is from memory.
- Hindsight Hierarchies' numbers were not seen, and it may not be about code.
- Mined specs can be wrong, so look at examples.
