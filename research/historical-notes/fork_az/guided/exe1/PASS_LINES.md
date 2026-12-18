# EXE1 pass lines (written 11:30, before any run)

All of this is a [PROPOSAL] test. Anything changed after a result is shown will be marked [POST-HOC].

## Test A: execution-guided guide
World: jepa1c's 117 split decisions. Train tasks = the 124 tasks with dense labels (xi_train, xi_train2: 72 decisions; pool_dense: 117).
Test tasks = the 14 held-out tasks (7 fixed suite incl. dedup + 7 descending combos incl. 4 desc-rank).
Strict mode: for each test task, every train task with the same behaviour (corpus fingerprint) is removed from training.

Exec guide: for each decision, the PARTIAL program = only its first step (cut / pivot partition, with header).
It is run on probe inputs of the task. Signals: do the children's outputs (old program on each part) compose to the
target outputs (concat with rec/id/drop in some order; or one child alone; or the answer inside one part), part balance
(cost), empty parts. Discretized signals x decision features go into the same logistic model as plain facts.
Variants: EXEC (exec signals only), EXEC+F (exec + plain facts), EXEC0 (no training: hand order by signals).
Baselines: plain facts, fingerprint nearest neighbour (jepa1c FP, strict), random.
Metrics: first proposal good (of 14), mean rank of first good, mean tries to first good (checks = runs+2 per decision tried;
also with the exec probe cost added: +1 per distinct partial program run).
3 seeds (probe set + training order).

- A1: EXEC or EXEC+F (named before running: EXEC+F is the main one) has mean rank of first good lower than plain AND lower than FP-NN AND lower than random, in strict mode, in 3/3 seeds.
- A2: its first-proposal success >= plain facts (strict) in 3/3 seeds.
- A3: its tries to first good, WITH probe cost added, lower than plain and FP-NN (mean over 3 seeds).
- A4: dedup rank <= 8 (FP-NN's jepa1c value) and desc-rank mean < plain strict (12.0) in 3/3 seeds.
- A5: 0 wrong in C for the program reached by EXEC+F's first good decision on each test task (that are in final.py's REF list; others checked against a Python reference I add).

## Test B: stepping-stone archive
World: list tasks built as chains of generic list steps (sort, reverse, dedup keep-order, distinct sorted, first k, item k, len, keep < first, drop first ...),
written in the lab language. A concept ladder: round r adds new tasks whose chains are longer (depth grows). Every task has a
unique behaviour (outputs on probes); target outputs come from the task's reference (= the slow program's role).
Solver: candidate = (start program) + 1 or 2 more steps, checked on the task's tests; tries = candidates checked.
- WITH archive: start points = archived solved programs, ordered by behaviour fingerprint distance to the target outputs and cost class; if none works, falls back to the plain search from the input.
- WITHOUT archive (same loop, same guide, same budget): start point = the input only (chains up to the budget depth).
- Guide in both arms: logistic ranker of the next step, trained on cheap dense labels (all 1-step extensions of the used start, labelled by running on probes), not only its own tries.
- Each round: train tasks of that round are solved and archived; held-out tasks of that round are tested BEFORE they may enter the archive.
- 7 rounds, 3 seeds (task sampling + probe set).

- B1 (main): WITH archive, mean tries per new task falls in at least 3 rounds in a row AND the last 2 rounds stay below round 1's value, in >= 2/3 seeds; WITHOUT archive does not show this, or WITH is lower in the last 3 rounds.
- B2: held-out tasks solved WITH archive >= WITHOUT, every round, summed over seeds.
- B3: 0 wrong in C for all solved programs (or a random sample of >= 30 if too many), checked against a Python reference.
- B4: audit: 0 held-out tasks in the archive before their test; report how many held-out tasks have a same-behaviour stone (must be 0 by construction).

Cheat audit for both: state whether the fingerprint carries the answer, and list all post-hoc changes.
