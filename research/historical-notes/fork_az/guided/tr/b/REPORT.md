# TR-B: how machines learn taste, and a "taste engine" (PROPOSAL, 2026-12-07)

## 0. What I read (honest)
- Read the ABSTRACT only (web page): OMNI 2306.01711, POET 1901.01753, DreamCoder 2006.08381, XLand 2107.12808, Voyager 2305.16291, SICA 2504.15228, LLM-as-judge 2306.05685, MAP-Elites 1504.04909, AlphaEvolve 2506.13131 (all https://arxiv.org/abs/<id>).
- Read PART of the full text (first ~100k characters): Darwin Goedel Machine https://arxiv.org/html/2505.22954v3 ; Absolute Zero https://arxiv.org/html/2505.03335v3 ; Gao et al. reward over-optimisation https://arxiv.org/html/2210.10760 (formulas below are from the text).
- FROM MEMORY only (not opened): novelty search (Lehman/Stanley), Go-Explore, Enhanced POET, ADA, Minimal Criterion Coevolution, Schmidhuber curiosity, Oudeyer IMGEP and learning-progress bandits, RND, RLHF/InstructGPT, DPO, Bradley-Terry, Constitutional AI, self-rewarding LMs, debate, weak-to-strong, aesthetic predictors, AI Scientist, FunSearch, ShinkaEvolve, Stitch/LILO, AlphaDev, superoptimisation, GAN, PAIRED, SWE-RL, continual learning (EWC, replay). Treat details of these as unverified.

## 1. Short answer
Nobody has a machine that "has taste" in the human sense. What works today is three plain parts:
1. a SIGNAL that is cheap and hard to fake (a test, a measurement, a learned judge),
2. a MEMORY of many different good things (archive), not one best,
3. a RULE for what to try next (curriculum): not too easy, not impossible, and new.
"Taste" in every system below = a stored, growing set of past choices + a scorer fitted to them. It stays honest only when something EXACT or something HUMAN keeps pulling it back. That fits our TASTE_DEF: exact axes decide; owner rulings only choose among exact-equal options.

## 2. Table: mechanism / free signal / anti-collapse / compute / CPU-only?
(1 = read abstract; P = partial full text; M = from memory)

| Line | Mechanism | Signal | Avoids collapse / Goodhart by | Compute | CPU-only version? |
|---|---|---|---|---|---|
| Novelty search, MAP-Elites (M, 1) | Keep behaviours that differ; MAP-Elites keeps the best one in each cell of a grid of chosen traits | distance in behaviour space; fitness inside cell | the archive forces spread; one cell cannot eat all | cheap | YES. Our fingerprints are already behaviour descriptors. |
| POET (1) | Pairs of (world, agent). New worlds only kept if not too easy/hard (minimal criterion); agents are swapped between worlds ("stepping stones") | agent score in world | world must be solvable-but-hard; transfer test | large (many cores) | Small yes: worlds = our exact toy tasks. |
| OMNI (1) | Among tasks the agent can LEARN (measured), ask an LLM which are INTERESTING (human notions) | learnability measured + LLM judge | learnability gate stops "interesting but impossible" | needs an LLM | Interest part needs a model; replace by exact "interest" (see 4). |
| XLand (1) | Huge task universe, tasks filtered by difficulty, population training, progress measured generation to generation | reward on held-out tasks | difficulty filter; fixed test set of human-solvable levels | huge | NO (idea only: fixed frozen test set). |
| Go-Explore (M) | Archive of visited states; return to promising ones, then explore | novelty cell counts | archive of stepping stones | medium | YES in exact worlds. |
| Voyager (1) | Curriculum proposes next task; skills stored as runnable code; self-check | env feedback, self-verify | skill library retrieved by meaning; skills are code that was checked | LLM calls | Library idea YES; proposer needs LLM. |
| AlphaEvolve / FunSearch / ShinkaEvolve (1, M) | LLM mutates programs; an EXACT evaluator scores; database keeps many | the evaluator (exact) | evaluator is exact so little Goodhart; island/diverse database | large | Evaluator + database YES; mutator = our enumerator/rewrite rules. This is our shape already. |
| Darwin Goedel Machine (P) | Agent edits its own code; test on benchmark; ARCHIVE of all agents; parent chosen "roughly proportional to score and inversely to number of children"; staged tests (10 tasks, then 50/200) to save compute | benchmark pass rate (20->50% SWE-bench) | archive keeps weak-but-different parents; staged cheap-first tests. Full text on reward hacking NOT read (appendix). | ~2 weeks, big API cost per run | Idea YES (parent rule, staged tests); not the scale. |
| SICA (1) | Coding agent edits itself, LLM reflection, 17->53% | benchmark | (not stated on page) | LLM | idea only |
| Absolute Zero (P) | One model proposes tasks AND solves them. Three kinds: deduction (program+input -> output), abduction (program+output -> input), induction (examples -> program). Proposer reward = 0 if solver never succeeds, else 1 - success rate (so hard-but-solvable pays most). Executor verifies; deterministic, run twice | code executor (exact) | learnability reward; determinism + safety filter | 7B-14B model training | The three task kinds and reward formula run on CPU with a simple solver. KEY idea for us. Authors report worrying outputs in one model ("uh-oh moment") and say oversight problem unsolved. |
| Curiosity / learning progress (Schmidhuber, Oudeyer IMGEP, RND) (M) | Reward = how much the model improved (or prediction error). Bandit over goal regions picks where progress is fastest | the learner's own improvement | learning-progress ignores pure noise (noise gives no progress); known trap: "noisy TV" for plain error | cheap | YES. Best fit: progress is measured on exact tasks. |
| RLHF, DPO, Bradley-Terry (M) | Fit a scorer so P(A beats B) = sigmoid(score A - score B); train policy against it (DPO skips the scorer) | human pair rulings | KL leash to old policy; | big | The pair-fit (Bradley-Terry) is tiny and CPU-fine. |
| Reward over-optimisation (P) | Gao et al: gold RM labels train proxy RM; push policy on proxy; gold falls. Formulas: best-of-n  R = d(a - b d); RL  R = d(a - b log d), d = sqrt(KL). Below ~2,000 comparisons the proxy barely beats chance. Bigger scorer and more data = less over-optimisation | proxy score | none free: only a gold check that the optimiser cannot touch | medium | The LESSON is free: never optimise hard on a learned scorer; keep a hidden exact check; ~2k labels is the floor. |
| LLM-as-judge (1) | Strong LLM picks the better answer; >80% agree with humans; biases: position, long-answer, self-favouring, weak reasoning | judge | swap order, length-control | LLM | no LLM here; same biases appear as "shorter wins" bug (our E6). |
| Self-rewarding, constitutional, debate, weak-to-strong (M) | The model (or rules, or two models arguing) gives its own preference labels | self-labels | needs a stronger anchor; labels drift | LLM | not as such |
| Aesthetic predictors, AI-Scientist reviewers (M) | A model fitted to human scores | human scores | known to be gamed by generators | medium | No. Our T1 already showed code features do not predict taste. |
| DreamCoder, Stitch, LILO (1, M) | Wake: solve tasks. Sleep: find shared pieces, add to the library; MDL idea = shorter total description of library + solutions is better | compression | library must pay for itself on tasks | medium | YES small; our results: learned library ~ random library on real code, wins on random exact tasks (C). |
| AlphaDev, superoptimiser (M) | Cost = real instruction count/latency, exact search | measured cost | cost is the truth | large | YES on tiny functions: our EFFICIENCY axis. |
| GAN, PAIRED (M) | Generator vs critic; PAIRED makes tasks hard for one agent and easy for another (regret) | critic / regret | regret keeps tasks solvable | medium | PAIRED regret = YES in exact worlds. |
| Continual learning, skill libraries, league training (M) | Replay old tasks; frozen old copies as opponents; store skills | old-task scores | frozen opponents/anchors | medium | YES: just keep an anchor set. |
| Self-play code (SWE-RL, M) | RL on real repo history, reward = similarity to the true fix | patch similarity | real history anchors it | big | no |

## 3. What the whole literature says about "taste"
- Taste is never free. It comes from (a) exact checks, (b) humans' pair rulings, or (c) an LLM that absorbed human text. We have (a) and (b). We have no (c) on this PC.
- Open-ended systems grow by an ARCHIVE of different things plus a "not too easy, not too hard" gate. Not by a better score.
- Every learned scorer gets gamed if optimised hard (Gao et al.). Guard = exact hidden check + stay close to what the scorer knew.
- Our own result still stands: wall on real code = coverage of known functions. So taste engine on real code first needs more real runnable memory. Taste can be developed faster in the exact worlds.

## 4. DESIGN: the TASTE ENGINE (proposal, not tested)
Plain picture: a workshop with a shelf. Makers make things. Judges score on exact axes. A shelf keeps the best-different ones. Owner rulings tilt which axes matter. Old tests check taste did not slide.

**Parts**
1. Makers (generators): (a) our enumerator in the exact worlds (13.6M evals/s engine); (b) rewrite moves on shelf items (inline, swap, merge pieces); (c) library recombination. No LLM needed.
2. Intent = the CUBE (what must hold). Hard gate: wrong = out. Never traded.
3. Exact judges (taste axes from TASTE_DEF): steps and growth rate, memory, robustness classes, generality, size (tiebreak only), reuse.
4. Learned critic = small Bradley-Terry fit over the axis numbers (a weight vector, not code features, since T1 showed code features fail). Trained only on owner rulings and on exact wins. Critic only RANKS; it never replaces the exact judges.
5. Shelf (archive, MAP-Elites style): cell = (intent cube id, behaviour class, efficiency class). Keep the Pareto front per cell, not one winner. Parent pick for makers: like DGM, favour high score, penalise items already used many times.
6. Curriculum (Absolute Zero + learning progress): new tasks are proposed as cubes; reward for a task = 1 - solve rate if solve rate > 0 else 0. A bandit picks task families where the shelf improved most recently. Add PAIRED regret: prefer tasks the strong maker solves and the weak maker does not.
7. Novelty: behaviour fingerprint distance to the nearest shelf item (we already have fingerprints). Value: Pareto-dominance on exact axes inside the cube. An item enters the shelf if it is NEW (far) OR BETTER (dominates a neighbour).
8. Owner rulings: when two shelf items are cube-equal and Pareto-incomparable, ask ONE question (A or B?). Update the Bradley-Terry weights. Rulings are stored with date, never deleted. Use our max-disagreement asker to pick the most informative pair. Aim: few rulings, ~2k is the proxy floor in Gao et al. for a big model, but a weight vector over ~5 axes needs only dozens.
9. Memory of taste: the weight vector over time + list of rulings + the shelf. "Own taste" = the weights it ends up with after rulings stop, plus which cells it keeps filling. It can also self-propose rulings (it predicts A over B and marks them "self"), which are tracked separately and never used to train the critic (avoid self-reinforcing drift).
10. Drift check (frozen anchors): fixed set of ~100 pairs with exact truth (cube-equal pairs where one is strictly faster or more robust) plus the owner's old rulings. Run after every update. Rules: critic must keep >= 95% on exact anchors and >= 90% on old rulings; else roll back the weight update. Anchors are hidden from makers (they only see the critic's rank, never the anchor ids).
11. Guards: gate before taste (cube + breaker); randomise order in pairs (position bias); no length reward except tiebreak; staged cheap-first tests (DGM); cap how hard makers optimise against the critic (pick best-of-8 not best-of-all, Gao); keep a hidden exact judge makers cannot query; dedupe by fingerprint; cap shelf per cell.

**Failure modes**: critic gamed (makers find axis combos the critic likes but are fake); shelf fills with trivial variants; curriculum drifts to easy tasks (progress = noise or tiny); taste frozen by early rulings; owner rulings inconsistent (cycles; detect and ask again); tasks proposed only inside what the engine already knows (coverage wall again); forgetting (old cells lose items when capped).

**CPU-only?** Yes for the exact-world version. Real-code version is limited by memory coverage (+2.7 points per doubling).

## 5. Five cheapest decisive experiments (exact worlds + real pool)
Write PASS_LINES first, as the brief demands.

**X1 Shelf beats winner-only (exact boolean world, 27,234 funcs).** Run makers 1h with (A) MAP-Elites shelf with parent rule vs (B) keep-best only vs (C) random parents. Measure: number of distinct behaviour classes reached and number of held-out hard tasks solved from the shelf as library. Pass: A >= 1.3x B on both, over 5 seeds, and A > C. Drop if A <= C (then archive structure is not the cause; our earlier "learned library ~ random library" would also be confirmed for this setting).

**X2 Curriculum gate (Absolute Zero reward on toy tasks).** Proposer reward 1 - solve rate (0 if none) with a weak solver (our enumerator with a learned library) vs random task sampling vs fixed easy->hard order. Measure: tasks solved on a frozen held-out set after equal compute. Pass: gate >= 1.2x random AND >= fixed order in 5/5 seeds. Control: shuffled success rates. Drop if gate = random (we saw self-play arena round 1 on real code gave -1 function, so expect risk).

**X3 Taste learning from few rulings (TASTE-EFF on real twins).** Simulated owner = exact rule (hidden weights over steps/growth/robustness/size). Fit Bradley-Terry on N = 10, 20, 50 rulings; test on 500 held-out pairs. Pass: >= 90% held-out agreement at N <= 50, and with max-disagreement pair choice reaching it in fewer than half the rulings of random pairs. Controls: shuffled labels (should be ~50%), "always pick shorter" baseline. Drop if it does not beat "shorter" by 15 points (then axes numbers carry no taste and T1 is general), or if noisy rulings (20% flipped) drop it below 75% and nothing fixes it.

**X4 Drift check catches a slide.** Deliberately corrupt: let makers optimise against the critic for K rounds with no anchors, then with anchors/rollback. Measure exact-anchor accuracy over rounds. Pass: without guard anchor accuracy falls >= 10 points (shows the failure is real), with guard stays >= 95% and shelf quality (hidden exact judge) does not fall. Drop if without guard there is no fall (then the guard is not needed here, keep it cheap) or if the guard blocks all progress (progress under guard < 50% of unguarded).

**X5 Own taste emerges and stays stable (real pool, 240 held-out targets / 3,343 functions).** Run the loop with a simulated owner for 200 rulings, then stop rulings and run 10 more rounds with self-labels held out of training. Measure: weight vector change after rulings stop (should be ~0), and rebuild count on the 240 targets vs a no-taste shelf. Pass: weight change < 5% of norm AND rebuild >= no-taste control +1 point; Control: random weights, shuffled rulings. Drop if no gain over control: real-code wall is coverage, not taste (the likely outcome per SUMMARY); then keep taste work in exact worlds only.

## 6. Honest limits
- Most papers here I know only from abstracts or memory; no number was reproduced.
- The design is untested. Taste = Pareto choice + learned weights is a narrow definition; "creativeness" is covered only as "new AND good on exact axes".
- Owner rulings are cheap to simulate but a real owner is noisy.

## Verdict (one line)
A CPU-only taste engine is feasible in the exact worlds (shelf + exact judges + small ruling-fit + frozen anchors); on real code it is capped by coverage, so test X1-X4 first.

## 3 best next ideas
1. X3 (taste from few rulings) first: cheapest, tests the owner-rulings channel directly.
2. X2 with Absolute Zero-style reward in the exact worlds: its three task kinds (run forward, find input, find program) are exact and free.
3. Add PAIRED-style regret to pick tasks: strong maker solves, weak maker fails.

## Drop this line if
The shelf = random parents (X1) and the gate = random tasks (X2): then neither archive nor curriculum help, and only more real memory matters.
