# LEAN1 PASS LINES (written BEFORE any result). 2026-12-07
Lean 4.36 (toolchain in ~/.elan, no Mathlib, no downloads). Kernel and worldmodel/ are not changed.
World: boolean laws as Lean theorems. Form A: over Bool (a b c : Bool). Form B: over BitVec 64 (a function = a 64-row truth table; the same law for ALL functions of 6 variables).
Lemma sets: L1 = the 88 laws the arena found alone (Dbasis.txt). L2 = ~100 more verified laws (from D1000, not in L1, spread over sizes). L3 = ~50 "what a made function does" lemmas (idempotent / commutative / associative / monotone / ignores a variable / has identity, for functions of size <= 8 from the exact table; tested on random inputs first, then proven). N = ~30 FALSE statements (control: Lean must refuse, Tier 0 must refuse).
Tactics tried per lemma (one at a time, own timing): decide, simp, omega, native_decide, bv_decide (Form B, also Form A), and a case split `cases ..; rfl`.

## Q1 speed
- P1.1 Lean-checked lemmas per hour at 1 process (batch mode, best single tactic per lemma, including the failed attempts' time): PASS if >= 1,000 per hour.
- P1.2 at least 95% of TRUE lemmas get proven by some tactic. PASS if >= 95%.
- P1.3 0 false statements accepted by any tactic (must be exactly 0).
- P1.4 memory of one Lean process <= 4 GB (report peak).
- Also report: cold single-lemma latency (separate process), Tier 0 time per law (bit-parallel exhaustive), Tier 1 time (SAT: cadical on a CNF, if no z3).
- "Tiered judge fast enough": PASS if Tier 0 + Tier 1 check >= 100,000 laws/hour AND Lean is only needed on <= 10% of what the arena proposes (we report the ratio by design: Lean only runs on laws that already passed Tier 0).
## Q2 tactic picker
- Picker = rule/bandit by lemma shape (number of vars, size, ops, form), trained on a train half of lemmas (L1+L2+L3 split 50/50 at random, 20 random splits), tested on the other half. Metric: first-try success (the first tactic tried works).
- Baseline: the best FIXED order (best order on the train half, so it is a strong baseline) and the declared order (decide, simp, omega, native_decide, bv_decide, cases). Control: picker trained with SHUFFLED labels.
- PASS: picker beats best fixed order by >= 20 points of first-try success on the test half (mean over splits, with spread), AND beats shuffled control. Also report time saved (mean cost to first success).
## Q3 proven store speeds up shrinking
- Reuse fork_az/taste/t4 (rew.exe, same 5000 programs, true min from the exact table). Tight budget: 60 states, slack +1 (the post-hoc setting of T4), paired per program. Arms: T textbook; T + P (P = Lean-proven store); T + R (random true rules, same count as P, 3 draws); P alone; none.
- PASS: T+P beats T by >= 3 points (paired difference, 95% interval above 0) AND beats T+R by >= 3 points.
## Q4 understands-how-it-works
- 20 machine-made functions (size <= 8), each: list of Lean-proven laws in plain words + exact difference to nearest twin (fork_az/pd). Hand check: every stated law true (re-evaluated), every twin difference true. PASS: 0 wrong in 20 AND the lists are informative (>= 3 proven laws each on average, >= 15/20 with a twin difference).
## Honest limits to report: real JS functions need a JS semantics in Lean (not built); proof-soil showed solver goals do not repeat across libraries; these results hold for the boolean toy world only.
