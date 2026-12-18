time: 2026-12-07T18:51:06.125Z
source: agent-af85156271fa3dca5.jsonl
(helper output, saved verbatim; not owner text)

TR-B is done. The full report is at C:\Users\ilver\Desktop\AI\fork_az\guided\tr\b\REPORT.md. It is a proposal; I ran no experiments.

**What I read**
- Abstract only (arXiv abs pages): OMNI 2306.01711, POET 1901.01753, DreamCoder 2006.08381, XLand 2107.12808, Voyager 2305.16291, SICA 2504.15228, LLM-as-judge 2306.05685, MAP-Elites 1504.04909, AlphaEvolve 2506.13131.
- Partial full text, first ~100k characters (arxiv.org/html/<id>):
  - Darwin Goedel Machine 2505.22954v3. Its reward-hacking appendix was NOT read.
  - Absolute Zero 2505.03335v3.
  - Gao et al. reward over-optimisation 2210.10760.
- From memory only, not opened: novelty search, Go-Explore, Enhanced POET, ADA, minimal criterion coevolution, Schmidhuber curiosity, Oudeyer IMGEP/learning progress, RND, RLHF, DPO, Bradley-Terry, constitutional AI, self-rewarding, debate, weak-to-strong, aesthetic predictors, AI Scientist, FunSearch, ShinkaEvolve, Stitch/LILO, AlphaDev, GAN, PAIRED, SWE-RL, continual learning. Treat the details of these as unverified.

**Main findings**
- Taste is never free. It comes from exact checks, human pair rulings, or an LLM that absorbed human text. We have the first two and no LLM, which matches our TASTE_DEF: exact axes decide, owner rulings only choose between equal options.
- Open-ended systems grow from three things: a cheap signal that is hard to fake, an archive of many different good items (not one best), and a gate for "not too easy, not impossible".
  - Absolute Zero's proposer reward is 0 if the solver never succeeds, else 1 minus the solve rate.
  - Darwin Goedel Machine picks parents roughly in proportion to score and inversely to how many children they already have. It also tests cheap-first (10 tasks, then 50 or 200).
- Learned scorers get gamed when optimised hard. In Gao et al., best-of-n reward follows R = d(a - b d) and RL reward follows R = d(a - b log d), where d is the square root of the KL distance. Below about 2,000 comparisons the learned scorer barely beats chance. The guard is a hidden exact check the makers cannot touch.
- On real code the wall is still coverage of known functions, so a taste engine is best developed in the exact worlds first.

**The design (all proposal, details in REPORT.md section 4)**
- Intent is the cube and is a hard gate: wrong programs are out, never traded.
- Makers are our enumerator and rewrite moves; no LLM is needed.
- Exact judges score the TASTE_DEF axes.
- A small Bradley-Terry weight fit sits on top of the axis numbers. It only ranks and never replaces the exact judges.
- A MAP-Elites style shelf keeps the Pareto front per cell of the behaviour fingerprint classes.
- The curriculum uses the Absolute Zero reward, a learning-progress bandit, and PAIRED regret.
- Owner rulings use one A-or-B question at a time, picked by our max-disagreement asker.
- Drift is checked by frozen exact anchors plus old rulings, with rollback below 95% (exact) or 90% (old rulings).
- Guards: the cube gate comes before taste, pair order is randomised, size is only a tiebreak, makers are capped at best-of-8, a hidden exact judge is kept, and self-labels are kept out of critic training.

**The five experiments (pass lines and controls are in REPORT.md section 5)**
- X1: shelf versus keep-best versus random parents, in the exact boolean world. Drop if the shelf is no better than random parents.
- X2: Absolute Zero style gate versus random and fixed-order curricula. Drop if the gate equals random.
- X3: taste from few rulings with a simulated owner, N up to 50 rulings. Pass is at least 90% held-out agreement, with a shuffled-label control and an "always pick shorter" baseline. Drop if it does not beat "shorter" by 15 points.
- X4: drift check. Pass needs a real fall of at least 10 points without the guard and at least 95% anchor accuracy with it. Drop if there is no fall without the guard, or if the guard blocks progress.
- X5: stability of "own taste" after rulings stop, and rebuild count on the 240 held-out real targets against a no-taste control. Drop if there is no gain over the control, since the wall is then coverage.

**Verdict (one line):** A CPU-only taste engine looks feasible in the exact worlds (shelf, exact judges, small ruling-fit, frozen anchors); on real code it is capped by coverage, so test X1 to X4 first.

**3 best next ideas**
1. X3 first. It is the cheapest and tests the owner-ruling channel directly.
2. The Absolute Zero reward on exact tasks. Its three task kinds (run forward, find input, find program) are exact and free.
3. PAIRED-style regret to pick tasks: ones the strong maker solves and the weak maker fails.

**Drop this line if** the shelf equals random parents (X1) and the gate equals random tasks (X2). Then neither archive nor curriculum helps, and only more real memory matters.
