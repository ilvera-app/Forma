# DERIVE1 pass lines (written BEFORE any result, 2026-12-09)
Target: the NO-TWIN functions (no other stored function with >=95% equal outputs on the 480 inputs, as in PRED1 leak test). Same folds (whole library groups held out, near-copies dropped).
Predictor "derive" = partial interpreter: split the function source into builtin-op chains / helper pieces, run the parts we know (table of builtin behaviours verified on stored data), execute on the input; fall back to type-level guess where it does not understand. No lookup of whole-function behaviour of other functions.
Pass P1: exact match on no-twin, informative positions: >= 20% overall AND 95% interval lower bound above PRED1 best (F6 10.3 no-twin all-position) . 
Pass P2 (alternative): property accuracy up >= 5 points over F4 on no-twin.
Pass C: curve slope per doubling of training libraries >= 2x PRED1's +1.4 points (i.e. >= 2.8).
Controls: echo, majority, shuffled (function -> other function's parts), leak test (target's own label deleted -> same result, by construction since derive uses no labels of the target).
Constraint test (idea 2): constraint filtering of latent-picked candidates must raise exact match and AUC/ECE.
Synthesis (idea 3): count verified reconstructions (equal on 480 + 200 fresh).
Honest rule: every missed line is FAIL; no rounding.
