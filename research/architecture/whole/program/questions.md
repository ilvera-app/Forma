# Which observation can change a decision?

14 December 2026 · [Two-row theorem](witness.md) · [Frozen program study](protocol.md)

The earlier [recovery result](../../intent/recovery/README.md) starts from one acceptable set of bindings, then asks what changes if a group is flipped. That argument needs a conjunction of independent binding requirements. Here consider competing programs with correlated conditions and different outputs. We cannot assume a previously accepted plan.

Take up to eight proposed programs with masses $w_i$. Keep all omitted probability mass separately. For any proposed example $x$, partition the candidates by their computed answers on $x$. Generate examples using pairwise counterexamples, two qualifying rows per hypothesis and an empty table. The construction in [the proof](witness.md) covers every distinguishable pair. The example set is small but not the whole space of potential questions. A query may distinguish several candidates at once.

## Decision value

For a remaining set $A$, an observation $x$ and its possible outputs $o$, call $A_{x,o}$ the subset giving output $o$. Let $B(A)=\max_{i\in A}w_i$ with value zero on the empty set. When a simulated reply is truthful and reveals the expected result, the best expected structural recovery within the list with up to $t$ replies has unnormalized value

$$
D_0(A)=B(A), \qquad D_t(A)=\max\{ B(A), \max_x\sum_o D_{t-1}(A_{x,o})\}.
$$

The result follows by conditioning on the first observation. Decisions in different children are independent. There is no need to divide the weights at each step. An unanswered or unmatched response must not be forced into the nearest interpretation. Keep omitted cases in the denominator. The optimum applies to this finite list, proposed questions, probabilities and reply model. In particular probability and validity are different.

Select the first question for one and two replies separately. Compare the two-step policy with a one-step policy used repeatedly and a fixed-seed random choice among the same available separating questions. Also consider what knowing just the expected output on the original rows would recover. Keep counts of probes, ties, responses that fit no member, and every remaining wrong choice. No unaided score includes a simulated answer. This test answers whether asking the right question *could* help, conditional on being able to get a trustworthy answer.

## A bounded guarantee even with one bad reply

Two programs are in the same behavior class if they agree on every legal table. A program's vector of expected outputs over the selected questions acts as a code. If every pair of distinct classes differs at $d$ or more coordinates and there are at most $e$ wrong replies and $u$ missing replies, identification within those classes is unique whenever $2e+u<d$. Otherwise, two explanations could agree with the available response vector within $e$ discrepancies each. By the triangle inequality their predictions can differ on at most $2e+u$ coordinates. This is the ordinary minimum-distance argument, applied to separating experiments.

For the diagnostic select a cover of distance three, greedily covering the most pairs that have not yet reached three. Prefer previously unused stimuli. Allow at most three independent review slots per stimulus, recording repetitions and charging every reply. Slots are hypothetical sources. A repeated log entry from one physical source cannot supply independent evidence. Verify distances explicitly. Decode when at most one mismatch remains and there is a single behavior class. Preserve ambiguity within a class. Test targeting the nearest competing profile with one wrong reply. Same rule, no edits, and no fabricated human response. A hidden true program missing from the list can still fool this code. Measure that failure explicitly.

Before final evaluation, check the optimizer against full independent enumeration on small panels, simulate every legal single-error response on small codebooks, and exhibit a counterexample to removing list completeness. Grade the full independent split only after recording primary programs, probes and controls. The purpose is to learn **which mechanism belongs in the architecture**. No part of this conditional simulation fixes an autonomous error or supplies the required human evidence.
