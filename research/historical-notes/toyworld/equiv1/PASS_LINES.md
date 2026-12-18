# equiv1 pass lines (written BEFORE the final run; NOT to be changed)

Pairs: (hidden, built) from core1_fix2 seeds 2 (s2b), 3 (s3), 4 (s4) variant Q6, and split1 final_hid. "Right" build = judge found no difference (the run's own "lost" flag false).
"Wrong" builds = every row with lost=true in core1_fix, core1_fix2, split1 results (deduplicated). Judge = core1_fix random/edge sets + judge3 + q1 edges + my own pool.

P1. 0 PROVEN-EQUAL on any known WRONG build (hard line).
P2. 0 PROVEN-EQUAL on any of 1,000 mutants that a judge input (or my witness search) shows different. (Mutants for which no difference is found are listed and looked at by hand; they are not counted as false.)
P3. PROVEN-EQUAL on at least 50% of the RIGHT builds (all four sets together).
P4. Every rule in the rule list passes its random test (all IEEE edge values) in BOTH evaluators; the planted wrong rule control (add(x,0)=x) is caught and removed.
P5. Every PROVEN-DIFFERENT witness differs in BOTH evaluators (100%).
P6. Normaliser fuzz: on 5,000 random programs, normal form gives the same output as the program on 200 inputs each, 0 mismatches.
P7. Every PROVEN-EQUAL pair re-checked on 3,000 judge inputs: 0 differences.
P8. Wall time of the whole final run under 30 minutes.
