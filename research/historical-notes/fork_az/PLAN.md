# FORK "ARENA": combined plan (from R1-R5), 2026-12-06. PROPOSAL. Not the main line.
Sources: fork_az/research/R1.md (self-play literature), R2.md (intent), R3.md (elegance + arena designs), R4.md (our own history), R5.md (engine on one CPU). Only R1 read papers properly; R2/R3/R5 are mostly from memory (re-check refs); R4 uses our reports unchecked.

## The arena in one page
- WORLD: our exact concept language (lw1/mg2) + exact interpreter. Seeded with REAL material from the start (night2/a pool of 2,238 runnable functions, night4 extractor, 1,150 real bugs), because no paper shows toy-only self-play transferring (R1) and our own toy wins never transferred (R4).
- JUDGE (the thing AlphaZero had): exhaustive on small finite domains (bit-parallel, R5); recorded real probes on real functions; pv4 proof only where it fits (15-26% of pool). Exact, cannot be fooled. Every result re-checked in lw1.
- INTENT (R2): the SET of functions that satisfy it = table of allowed outputs + exact laws; combinators both/either/fallback/cond/restrict/map/filter/pipe/inverse/fanout. SENSE TEST (cheap to costly, stop at first failure): well-typed -> not contradictory (z3 unsat core) -> a short program exists -> not trivial/not a rediscovery -> every part load-bearing; soft: synergy, identifiability, learnability (not 0%, not 100%). Vague->sharp by asking the one input where small consistent programs disagree most.
- GATE (R1, "Survive or Collapse" 2026): which self-made tasks may enter training is THE lever. Gate = deterministic, new, non-trivial, not hard-codable, solve rate strictly between 0 and 1. Our exact judge allows a perfect gate.
- TASKS: solvable by construction (CrossBeam trick: enumerate programs, their outputs become targets, size known) + mutations of real pool functions + real bug pairs + proposer-with-witness (must hand in a hidden solution).
- ARENAS (R3): A Race (two solvers, shortest correct wins, shared library grows); B Planter vs Finder (plant bug / find breaking input within a query budget, uses real bugs); C Concept market (concepts earn royalties only on held-out gain).
- ELEGANCE (R3, R4 warning): exact correctness gate FIRST; then a Pareto vector (length/MDL, reuse gain via Stitch-style compression, proof/check cost, concept count) with hidden random weights per round, future-payoff re-score on later tasks, true-minimum audit by exhaustive search on small tasks. WARNING (R4): real fixes are longer than buggy code in 82% of pairs, so "shorter wins" rewards the bug unless the judge/breaker is strong -> elegance only AFTER a strong breaker.
- ENGINE (R5): native bottom-up enumeration with behaviour-vector dedupe (86% duplicates in a 15 s toy), bit-parallel judge, hash-consing, size-indexed tables; beam not MCTS; nets read behaviour vectors not code text; plain enumeration is the control for every learned claim; ~4 Idle workers, ~1.2 GB each; memory wall around size 13-14. A week of PC time = ~1e4-1e6 solved tasks at size 11-13.
- LEARNED PARTS LAST (R4): small guide net trained only on the arena's own gated successes; library learned by compression. Everything learned must beat enumeration and a shuffled/random-library control at equal budget.
- FROZEN INTENT MODEL: closed-vocabulary S-expressions with word spans; unknown words -> explicit holes; never invents a law. Edges only.

## Test ladder (each: pass line + control written BEFORE numbers; stop at first clean FAIL; report plainly)
E1 ENGINE: native size-indexed engine >= 5M evals/s/core and >= 80% duplicates dropped at size 11. [R5 T1, ~0.5 day]
E2 WORLD+JUDGE: boolean 6-var exhaustive world: finds every function of size <= 8; count equals independent Python truth-table on 1000 samples; difficulty ladder exists (not trivial, not empty); sense test on 10,000 random compositions: 0 false "contradictory", >=95% agree with brute force, >=10% sensible with spread of sizes. [R5 T2 + R2 T2 + F1, ~1-2 days]
E3 GATE+TASKS: gated arena tasks vs gate-off vs random-grammar; check difficulty and diversity; no collapse over rounds. [R1]
E4 GUIDE vs ENUMERATION: guide net trained on gated tasks vs plain enumeration at same node budget on 500 held-out tasks: >= +20% solved, no longer programs; controls shuffled labels. [R5 T3]
E5 LIBRARY GROWTH: 3 rounds, learned library beats random-subtree library of same size by >= 15% total length, and beats frozen language on held-out. [R3 T3, R4 H1, R1 T2]
E6 BREAKER/ELEGANCE GATE: among bug pairs generic probes cannot separate, how often is buggy code the shorter one; breaker must separate >= 50% (was 26.6%). Decides what elegance may reward. [R4 H3] (cheap count first)
E7 TRANSFER (decides the fork): held-out REAL pool functions, 20 examples each: arena solver vs night2/b memory baseline 27-31% and plain enumeration. Must win by >= +5 points, paired, 3 seeds.

## DROP THE FORK IF (union of R1-R5)
- E2 shows the world is trivial/exhausted by brute force in minutes, or sense test yields almost no sensible compositions;
- real pool functions mostly cannot enter the exact judge, so the arena only ever sees toys;
- learned library no better than random library; guide no better than enumeration;
- every elegance score gamed within a day and future-payoff check cannot fix it;
- E7 stays at or below the 27-31% baseline (third "toy wins don't transfer" result).

## Honest expectation
Pieces (engine, exact judge, library compression, gate) are known and CPU-feasible at small scale; the open question is E7 transfer and E5 creativity. Probability it beats the baseline on real functions: unknown; prior from our history and literature is LOW. It is still the only direction so far that makes its own training data, which was the diagnosed wall (R4). Cost: ~1-2 weeks of PC time to reach E7.
