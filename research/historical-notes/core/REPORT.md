# CORE: research for a new core with a higher ceiling (2026-11-25)
(Written by a helper agent; saved by the main session. Papers opened in full: CrossBeam 2203.10452, LambdaBeam 2306.02049, ExeDec 2307.13883, tree diffusion 2405.20519; others abstracts/snippets as marked in the agent's table.)

## Pick
A. EXECUTION-GUIDED BOTTOM-UP BUILDER (CrossBeam / LambdaBeam / ExeDec family): the net does not write a whole program blind; it builds pieces, the exact checker RUNS every piece on the rows, the net SEES the values each piece computes and which output cells are still wrong, and picks what to combine next (plus ExeDec-style subgoals = blurry targets). Proven laws and library concepts enter as free moves. Zoom: child specs are subgoals.
Evidence: CrossBeam +62% tasks vs BUSTLE with ~20x fewer candidates; near 100% up to size 16 where others hit 0% by size 13; LambdaBeam 67.2/100 (+24% over next best incl. an LLM); ExeDec 2-4x on compositional generalisation.
B. TREE DIFFUSION with execution feedback (Kapur et al.): best fit to the owner's diffusion picture; evidence only for graphics; risk: exact tables give no smooth feedback.
C. BIG PRIOR + REFINEMENT LOOP (SOAR, ARC test-time training): strongest numbers on hard tasks, but needs a big pretrained model + GPU; drifts toward an LLM.
## First step
Run the no-AI bottom-up enumerator with value merging vs our net at equal time (does the learned part add anything?), then a tiny learned CrossBeam-style scorer. (Being done in dx1.) Prototype here NOT run: free RAM was 2.5-3.1 GB.
