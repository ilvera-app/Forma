time: 2026-12-06T20:31:51.987Z
source: agent-a10799bc46a3e2840.jsonl
(helper output, saved verbatim; not owner text)

R3 is written: C:\Users\ilver\Desktop\AI\fork_az\research\R3.md. It is a PROPOSAL only. I ran nothing and did no web search. All cited work (DreamCoder, Absolute Zero, asymmetric self-play, PAIRED, AlphaStar league, POET, MAP-Elites, Nash averaging) is from memory, so names and years may be slightly off.

What is in it, in short:
- **Nine elegance measures.** For each: how it is gamed and how to fix it. The measures are MDL, Kolmogorov/Levin Kt, compression progress, reuse gain, proof cost, concept count, symmetry, branch count and cognitive load.
- **Principled versus proxy.** MDL, Kt and reuse gain are principled. The rest are tie-breakers or weak proxies. Compression progress is for rewarding the proposer, not for judging programs.
- **Gaming-resistant combination.**
  - An exact correctness gate on the whole domain.
  - A Pareto vector instead of one number.
  - Hidden random weights each round.
  - A re-score of winners on later tasks (future payoff).
  - A true-minimum audit by exhaustive search on small tasks.
  - A critic role that looks for shorter programs with the same behaviour.
  - Tasks that come in families, so a lookup table cannot win.
- **Game formats surveyed.** Proposer vs solver, solver race, PAIRED, breaker, generator vs critic, Elo (and why it can miss cycles), league, population-based training, and novelty/quality-diversity.
- **Library over time.** Old winners get shorter for free when a concept is added, so scores must be re-based and re-checked. I list the library risks (bloat, lock-in, library doing all the work) with guards.
- **Key insight.** On a tiny exact domain the set of behaviours is finite, so the arena is CLOSED, not open. Openness has to come from growing the domain and language in stages. Eight collapse modes are listed, each with a guard.
- **Three arenas, each with players, moves, reward, anti-gaming rules and failure modes:**
  - **A, Race.** A proposer must give a hidden witness program. Two solvers race, and the shortest correct program wins. A shared library grows.
  - **B, Planter vs Finder.** A planter plants bugs, and a finder must find a breaking input within a query budget. An optional fixer is paid for the smallest patch. It uses the exact judge and the 1,150 real bugs.
  - **C, Concept market league.** Agents propose concepts and a critic attacks them. A concept earns royalties only on held-out gain. The league keeps a museum of old agents and exploiters, plus a diversity archive.

**(a) Best 3 ideas**
1. Score = exact gate + Pareto vector + hidden weights + future-payoff recheck + true-minimum audit.
2. The proposer must give a witness solution and is paid for tasks one solver solves and another does not.
3. Concept royalties paid only on held-out gain (arena C), plus the planter vs finder arena (B) as the one with a real-bug check.

**(b) Cheapest decisive tests** (pass lines and controls are proposals, set before running)
1. Gaming test, no learning: a hill-climber against plain size vs the combined score. Pass if it gives fewer degenerate winners and a smaller gap to the true minimum. Control: random weights.
2. Witness-proposer vs random-task-generator test. Pass if it gives at least double the useful tasks and better solving on held-out hand-written tasks. Control: random generator at the same compute.
3. Library test: the learned library must beat a random library of the same size by at least 15% in total length. For arena B, the finder must find at least 20% more held-out real bugs within 8 queries than the random and boundary-value baselines.

**(c) Drop the whole fork if:**
- The tiny world is exhausted by brute force in minutes, with no ladder of difficulty.
- The learned library is no better than a random one.
- Every elegance score is gamed within a day and the future-payoff check cannot fix it.
- The arena solver fails to beat enumeration or the 27-31% memory baseline on held-out real functions. That one decides, because toy wins did not transfer before.
