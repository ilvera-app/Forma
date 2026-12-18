# W2 PASS_LINES. Written BEFORE the final runs. Never changed after.

Start point (W1): old 12-layer loop 148 right of 186 (old net: 166), WRONG 0. Held: expressible 517 of 888 (58.2%), solved 30 (exact, aimed, non-constant), hand check 23 of 30 right, 7 wrong = identity fits of string functions.
Held = data_night held concepts (repos never in train). Same counting rules as W1 PASS_LINES.md.
New in W2: (1) heavier old-data replay for the net, (2) mutation inputs (real function run on mutated table inputs; rows where output != input / output changes / throws are used as aimed inputs AND as extra table rows before fitting), (3) generic objects (sort obj, tokens oget ohas okeys olen) and FAILURE (token THROW; a throw is an output class; exact check compares throw with throw), (4) boolean-formula and failure-guard leaves (exact on table, then checked against the real function).
"Expressible" (W2) = every input type and the output type is in the W2 vocabulary AND >= 8 rows stay inside the sorts (a throw row counts as inside) AND >= 4 rows are not throws.
"Solved" = program equals the REAL function (fresh inputs + aimed + mutation inputs, throw compared with throw when the table has throw rows) on all checked inputs; the table output is not constant (a table with only throw + ONE value is counted constant); table-only fits do NOT count.

P1  OLD LOOP: no-pool 12 layer projects, e139 config (same script as W1 loop), W2 net with its old-vocabulary mask: right >= 166 of 186, WRONG = 0.
P2  HELD SOLVED: >= 45 concepts (W1: 30).
P3  HELD KEEP: of the 23 hand-verified-right W1 held solutions, W2 solves >= 20 again.
P4  HELD EXPRESSIBLE (W2 definition): >= 65% of the 888 (W1: 58.2%).
P5  HAND CHECK: 30 random solved (I read each program against the real source): >= 27 truly right.
P6  RECHECK with NEW seeds of ALL solved: 0 differ.
P7  MUTATION: of the 7 wrong W1 identity fits, >= 6 are no longer reported solved (either refuted or fixed).
P8  FAILURE CLASS: >= 5 solved held concepts whose table has throw rows (and a non-throw part that is not constant).
P9  OBJECTS: >= 5 solved held concepts with an obj in scope or output.
A miss is FAIL. Never rounded.
