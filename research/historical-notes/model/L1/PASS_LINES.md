# L1 PASS LINES (written 2026-11-24 before the final analysis runs; never changed)
Mining (mine.mjs) was already run once on the 73 repos when this was written (labels only, no analysis yet). Lines are about the analysis that follows.

Levels: every facet is built at several levels (repo -> component -> sub-component -> function pair -> function). Lines are per level where it makes sense.

R1 RULES, function level (pairs inside a repo). A "rule" = a template (inverse, idempotent, involution, agree, absorb, normalised, commute, valid_input, establishes, keeps_pred, same_verdict, below, same_order, commutative, idem_bin, assoc, homomorphism) that held with 0 violations on set A (mine), B (fresh), C (fresh), non-trivial.
 - R1a: >= 300 DISTINCT cross-function rules (f != g, distinct by template + body hash of f and g, so copies do not count twice).
 - R1b: on the final fresh set D (new seed, new vocabulary, never used to pick rules): 0 refuted. Any refuted rule counts as a failure (reported, not hidden).
R2 RULES, repo level (between components): >= 100 distinct held rules whose two functions sit in DIFFERENT real files (round trips across modules).
R3 ARCHITECTURE (components) vs real files, the same repo set and metric as E96 (repos with >=8 concepts and >=2 file groups, ARI, oracle k):
 - R3a: mean ARI vs files >= 0.25 (E96: 0.12). R3b: ARI on the 10 whole held-out repos >= 0.25. R3c: mean ARI vs directories >= 0.20 (E96: 0.10).
 - R3d: nested tree with a DYNAMIC number of levels (no oracle k): mean ARI vs files >= 0.15 at the best of its own levels.
R4 PREDICTION on never-seen repos (10 whole held-out repos):
 - R4a: ranking of (pair, template) candidates: precision at K=number of true rules (R-precision), model >= best baseline + 10 points (absolute). Reported pooled and on the no-twin subset.
 - R4b: component membership ARI of the model trained on other repos >= best baseline + 0.10.
R5 USE CASES (top level): entry points found from behaviour only (no layout, no names): F1 vs real exports >= best simple baseline + 10 points. Use-case groups are made at each tree level.
R6 MIGRATION: rules as proof obligations: on mutants (broken rebuilds) that the function's own table cases do NOT catch, the cross-function rules catch >= 10%.
R7 PROOFS: >= 3 mined rules proved in Lean (on a hand-copied model of the function; label this).
