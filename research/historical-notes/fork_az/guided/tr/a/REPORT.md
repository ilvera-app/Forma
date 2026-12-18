# TR-A: how taste, creativity, sense and intent are learned (2026-12-07)
Plain words. PROPOSALS, none tested.

## Sources
READ (web page opened, short summary only; some were wikipedia pages that were thin):
- Schmidhuber, creativity page: https://people.idsia.ch/~juergen/creativity.html
- Chunking (Chase-Simon): https://en.wikipedia.org/wiki/Chunking_(psychology)
- Deliberate practice: https://en.wikipedia.org/wiki/Deliberate_practice
- Tacit knowledge: https://en.wikipedia.org/wiki/Tacit_knowledge
- Cooperative principle (Grice): https://en.wikipedia.org/wiki/Cooperative_principle
- Computational creativity: https://en.wikipedia.org/wiki/Computational_creativity (first 100k chars)
SKIMMED only (page gave almost nothing): Boden wiki, Hume wiki, Thurston abstract (arxiv math/9404236), Wundt curve (404).
FROM MEMORY (not checked now): Boden 3 kinds, Maher/Grace, Wundt/Berlyne, Csikszentmihalyi, Kaufman, Hofstadter, Alexander, Hardy, Poincare, Hume's five qualities, Bratman, KAOS, Knuth, Kolmogorov/MDL, Dijkstra/Hoare (no quotes used).

## 1. Creativity
What people say:
- Boden (memory): 3 kinds. COMBINE old ideas in a new way; EXPLORE inside a known space of ideas; TRANSFORM the space itself (change its rules). Computational-creativity page confirms explore vs transform.
- Novel + valuable + surprising (Maher, Grace; memory). Novel = not like what I have seen. Valuable = meets the goal. Surprising = I did not expect it.
- Schmidhuber (read): beauty = few bits needed to store the thing, given what I know now. Interesting = how much that number DROPS as I learn. Random data: no drop (boring). Already known: no drop (boring). Learnable-but-not-yet-learned: big drop (fun). Reward = compression progress.
- Wundt curve / flow (memory): liking peaks at middle difficulty; flow = challenge matches skill. Same as Schmidhuber: work at the edge of what you can learn.
- Hofstadter (memory): good ideas come from letting concepts bend (analogy), not fixed symbols.
Computational reading:
- Exact: novelty = distance of behaviour fingerprint to nearest pool function (we have 3,343 fingerprints). Value = passes the cube (intent). Surprise = prediction error of the machine's own guess of the behaviour. Compression progress = drop in bits to write the memory library after adding the item.
- Learns from: its own memory. Free signal: "does adding this make the whole memory shorter / rebuild more held-out targets". No human label.
- Boden map: combine = join pieces; explore = search the space; transform = add a new piece that changes what is easy to say (a new library block).
Have already: behaviour fingerprints, gate (drops duplicates/trivial), library learning (E, C), coverage wall (+2.7 points per doubling).
Test: after adding K items picked by "biggest compression drop", does held-out rebuild beat K items picked at random, and beat K picked by "most novel"? Fail if equal (E3/C already hint library choice barely matters on real code, so a fair prior is: fail).

## 2. Expertise and taste
- Chase-Simon (read): experts remember real positions in big chunks; random positions: gap shrinks. So expert "sense" = a large store of chunks (thousands) that real situations match.
- Ericsson (read): deliberate practice = clear goal, instant feedback, repeat, graded harder, teacher designs. Critique (read): explains little in some fields (about 1 percent in professions), so do not over-trust it.
- Polanyi (read): we know more than we can tell; passed by watching and copying beside a master, not by rules.
- Transmission (memory): apprenticeship, critique ("this one is better because..."), canons (a short list of models to copy). Perceptual learning: after many examples, quick judging with no reasons.
- Alexander patterns (memory): named reusable solutions with the situation they fit.
- Hume (skimmed): taste differs by feeling but can be refined; best judge = practiced, compares many, no prejudice, delicate. The agreement of such judges is the standard.
Computational reading:
- Sense = fast scorer trained on MANY comparisons. Free signal: pairs of programs with the same behaviour (twins) differ in steps, size, crash classes: exact labels for "better on axis X". Our T1 found taste not predicted by code features, so the scorer should use BEHAVIOUR (profile at sizes n, 2n, 4n), not text.
- Canon = small set of top-front programs per cube. Critique = one-line exact difference (we have D, L).
Have: twins, efficiency profiler, semantic diff, Pareto front (TASTE_DEF).
Test: train a quick scorer on twin pairs from pool A, test on pool B twins (held out by function family): beats shuffled labels and a "fewer lines" rule? Drop if within noise of "fewer lines".

## 3. Elegance in maths and code
- Hardy/Poincare (memory): beauty = economy plus surprise plus inevitability; Poincare: beauty guides which ideas to pick. Thurston (abstract only): progress = understanding, not only proof. Proofs from the Book (memory): the shortest, clearest proof.
- Kolmogorov/MDL (memory): best theory = shortest (theory + the data given theory). Beauty as short description.
- Smells, design patterns (memory): hints that a known simpler form exists (duplicate code = missing abstraction).
- Knuth (memory): write programs for people to read.
Trade-off: simple vs general. MDL gives a price for both: cost of the program plus cost of the cases it gets wrong.
Computational reading:
- Exact: description length of a function in the library language; duplicated subterms count; MDL total over a whole task set (a shared helper pays off if used >= 2 times).
- Free signal: the library compression itself.
- We know: shorter-wins rewards the bug (53%). So MDL must be applied only after the cube and a strong breaker pass: length as TIEBREAK among identical behaviour.
Test: on twins that pass the breaker, does the MDL-with-shared-helpers choice match the faster/more robust twin more than 50 percent, and more than plain length? Drop if not above plain length.

## 4. Intent
- Grice (read): said vs meant; hearers assume you are informative, true, relevant, clear. So a vague request has a likely meaning; ask only when the meanings differ.
- Bratman (memory): plans are commitments that stay stable and filter other options: like "must never change".
- KAOS goals (memory): goals refined to sub-goals, with obstacles, constraints, who owns it. Spec vs implementation: spec says what holds; code says how.
- Dialogue (memory): people refine by examples, counterexamples, "not that one".
Computational reading:
- Cube = exact. Max-disagreement questions (T3) = relevance/quantity maxim in exact form. Invariants = rows the owner marks fixed; keep them as a meet. Negotiation (J) = 1.86 rounds in toy.
Free signal: counterexamples from the breaker: each one is a free "not that".
Have: cube, question asker, negotiation, breaker. Failure: on real code only 50/120 targets had a close piece, so asking cannot beat fixed rows (A).
Test: from vague words, can the machine's first question list shrink candidate behaviours faster than fixed rows ON TARGETS WHERE a close piece exists? Drop if equal.

## Ranked mechanisms (continuous improvement, own taste)
1. TWIN SCORER (sense). Train a fast scorer on exact twin comparisons (efficiency, robustness, generality profiles). Cheapest test: held-out family split, vs shuffled labels and fewer-lines. Drop: not above fewer-lines.
2. COMPRESSION-PROGRESS CURRICULUM. Pick next work by biggest drop in library description length (Schmidhuber). Test: same budget, held-out rebuild vs random and vs most-novel picks. Drop: equal to random.
3. EDGE-OF-LEARNABILITY PICKER. Pick targets the machine solves about half the time (Wundt/flow), by tracking its own solve rate per family. Test: rebuild gain per hour vs easy-first and hard-first. Drop: no gain.
4. OWN TASTE BY REPEATED RULINGS. Each owner ruling (A over B) updates axis weights; machine proposes the pair where candidate tastes disagree most. Test: guesses next ruling above 50 percent after 10 rulings, vs fixed equal weights. Drop: not above equal weights (T1 warns tastes may be random).
5. MDL LIBRARY WITH PRICE. Accept a new helper only if total length of all solved tasks falls (shared use). Test: library size vs held-out coverage against count-based picks. Drop: no better than random library (earlier E3 result).
6. CANON + COUNTEREXAMPLE LOOP (intent). Keep Pareto-front programs per cube as the canon; each breaker counterexample is stored as a "not that" row. Test: rows needed to pin a target vs fixed rows, only on targets with a close piece. Drop: equal to fixed rows.

Honest limit: our biggest finding is coverage of real code. Mechanisms 2, 3, 5 only help if they raise coverage per doubling above +2.7 points. If none does, taste stays a small side tool.
Verdict: theories agree the free signals are exact (compression drop, twin differences, counterexamples); none proven for real code.
Next 3: mechanism 1 test; mechanism 2 test; mechanism 4 on 10 rulings.
Drop this line if: all of 1, 2, 4 equal their controls.
