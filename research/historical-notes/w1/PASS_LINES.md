# W1 PASS_LINES. Written BEFORE the final runs. Never changed after.

Measured before writing (coverage.py, no net run): data_night real L0 concepts. Train 10,326 (6,793 with a table), held 888 (710 with a table).
BEFORE (T1 rule, 24 fixed types): expressible 1,048 of 10,326 train (10.1%), 78 of 888 held (8.8%).
Type-level census of what W1 can add (coverage.py): sum/any 33.9%, + opaque members fn cls map set big 36.9%, + list of any 45.7%, + many-field records 46.5%, + generic object 55.9% (train); held 45.9 / 48.5 / 59.5 / 62.5 / 70.3%.
Main-session note (innov35): 33% of concepts have no table at all (methods); they can never be solved from rows. Not W1's job.

"Expressible" = every input and the output type is in the W1 vocabulary AND >= 8 table rows stay after dropping rows outside the sorts (computed by the built vocab, not by the census).
"Solved" = the program equals the REAL function (re-run on fresh inputs) on all checked inputs where the real function returns a value; inputs = aimed from the function's own number AND string literals and regex characters (new W1 sampler) plus random; the output of the real function is not constant on the table. Table-only fits do NOT count as solved. Concepts that cannot be re-run count as not solved.
Held = data_night held concepts (repos never in train).

P1  EXPRESSIBLE, train: >= 40% of the 10,326 (before 10.1%).
P2  EXPRESSIBLE, held: >= 40% of the 888 (before 8.8%).
P3  SOLVED, held (exact, aimed, non-constant): >= 33 concepts (3x the old 11; the old 11 used the weaker table check, so this is harder).
P4  SOLVED, train: more than T1's 97 survivors (141 minus the 44 that literal-aimed inputs refuted, per innov35 E145): >= 250.
P5  HAND CHECK of 30 solved ones (random, mixed train/held, I read each program against the real source): >= 25 truly right.
P6  Independent recheck of ALL solved ones with NEW seeds: 0 differ.
P7  Loop: no-pool 12 layer projects, e139 config (DECDEDUP=1 VMEMO=1 ./full.sh), W1 net with its old-vocabulary mask: right >= 160 of 186, WRONG = 0 in every run.
P8  Aimed inputs matter: the new sampler must refute >= 20% of the exact-checked pairs T1 got with the old sampler (shows trivial fits die). (Check only; not a goal for W1 to keep them.)
A miss is FAIL. Never rounded.
