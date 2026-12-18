# M18 PASS_LINES (learn the missing proof moves + clean up bloat). Written BEFORE the final runs. Never changed after.

Honest note on what was seen before writing: the pipeline was built and run once in an exploring way (pairs, gaps, candidates, Lean, tables, bloat). Those exploring numbers were seen:
proven share base 110/159 = 69.2%; with the new moves about 73%; bloat about -21%. So the main lines below are set near what the exploring runs showed (they test that the final clean run
reproduces them and that nothing unsafe slipped in). The two "STRETCH" lines are the example lines from the task brief (+10 points, -30%); the exploring runs said they will FAIL, and they are reported FAIL if they fail.

Data: 159 (spec, built) pairs = 52 real-code items (innov E89) + 67 + 40 right builds of the m13 loops (combined / learned-only). Base = the 84 proven moves of M12 (certify of m13). Decoder pieces = 303 outputs in model/m16c/out/final/dec_exprs.log (2,014 nodes).
Two halves (hash of the program name; pieces by index parity). A table used on half f is mined ONLY from the other half. "Seed" moves and "hand" moves are proposals written by a person after reading the gap list / the E89 list (flagged, not mined).

P1  At least 20 REALLY NEW proven moves (the old table cannot already prove the rule), each a Lean theorem: compiled, standard axioms only, no sorry, no axiom declaration.
P2  Safety, 0 false accepted:
    a) Lean accepts 0 of >= 150 planted false rules (look right on ordinary numbers, false on NaN/-0/Inf) + 10 named false rules (3 wrong E89 answers, the number flip without the never-NaN guard, ...);
    b) 0 of >= 400 mutants (a built program changed so that it differs from the spec on some input) get a proof trail;
    c) Lean accepts 0 planted false constant folds;
    d) 0 of the pairs with a proof trail differ from the spec on 1,500 aimed inputs (>= 500 checks over all tables).
P3  Every constant-folding step that is used (pairs and decoder pieces) has a Lean proof (all of them proved).
P4  Held-out gain: proven share of the 159 pairs with the half-mined tables (no seed, no hand) >= 70.0% (base 69.2%).
P5  Gain with all new moves (mined + seed + hand, all data): proven share >= 72.2% (base + 3.0 points).
P6  E89 (innov): at least 4 of the 12 "right but unproved" real items become proven; the 3 truly WRONG answers stay unproved.
P7  STRETCH (task brief): proven share >= 79.2% (+10 points).
P8  Bloat: decoder-piece nodes with the half-mined tables (+ seed) <= -18% (before 2,014 nodes; baseline of the old 84 moves reported next to it).
P9  STRETCH (task brief): bloat <= -30%.
P10 Every rewritten decoder piece that has all its variable types known (>= 200 pieces) behaves the same on aimed inputs: 0 DIFFERENT. Every rewrite step carries a theorem name or a fold id.
P11 No loss: with the all-data table 0 pairs lose their old proof trail; with the half tables at most 1.
P12 check.py runs in under 5 minutes and prints SUMMARY PASS or SUMMARY FAIL (SUMMARY FAIL is expected because P7 and P9 are stretch lines); Kernel.lean sha a109d06941d54fd4 unchanged; nothing outside model/m18 written.
