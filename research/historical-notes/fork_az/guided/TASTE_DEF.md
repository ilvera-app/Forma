# TASTE: a first definition (PROPOSAL, 2026-12-07; owner: "taste can be in different things, e.g. the most efficient algorithm")
Intent = the CUBE (what must hold): a partial table / set of allowed behaviours (fork_az/guided/m1/MATH.md: exact, refinement = fill a row, combine = meet).
Taste = a PROFILE over several exactly measurable AXES, applied only AMONG programs that satisfy the same intent cube. A taste is a choice of axes + how to trade them (a Pareto front, with weights only when the owner rules between two candidates).
Axes (each exact, computed by the tool belt, no human labels):
- EFFICIENCY (the owner's example): steps on probe inputs and how steps GROW with input size (complexity class by profiling at sizes n, 2n, 4n...), memory/allocation, early exit.
- ROBUSTNESS: how many input classes it handles without throwing / giving undefined (semantic-diff classes).
- GENERALITY: works on a larger domain of the same intent (wider types, more sizes) without changing.
- SIMPLICITY: size / depth / branches / duplicated subterms (careful: 'shorter wins' rewards the bug; only a TIEBREAK among behaviour-identical programs, after a strong breaker).
- REUSE: expresses itself through known concepts (library).
Rules: taste never overrides the cube (correct first); the cube + a correct breaker decide 'same'; taste is then a point on a Pareto front; a ruling A-over-B (owner) cuts the weights. Efficiency is the first axis because it is exact, measurable and not stylistic.
Tests: TASTE-EFF (efficiency axis on real twins), then add robustness/generality axes.
