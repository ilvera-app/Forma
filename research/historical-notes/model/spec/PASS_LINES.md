# PASS_LINES (written before the final runs; M1 + M2). Numbers are measured by scripts in this folder.
Set after the first dev runs of the miner and the Lean subset (about 6 functions), before the final runs. Never changed after the final runs.

M1 spec logic
- P1.1 Must-fail control, pure statements: planted FALSE statements (near-true mutations of mined true statements, each confirmed false by an independent oracle search) are rejected by the evaluator: 100% (controls.ts). A planted statement that the oracle cannot refute is not counted but is listed.
- P1.2 0 false statement accepted: every accepted mined statement of the 180 real functions, re-checked by the oracle (bigger independent sample set, dense integer grid), is never refuted.
- P1.3 Must-fail control, tables: planted false table cases are rejected: 100%.
- P1.4 Effect statements: planted false effect statements (wrong count / order) rejected 100%; accepted effect statements never refuted by the oracle.
- P1.5 Lean: planted false variants of the Lean-translated statements and table cases are rejected by Lean: 100% (0 accepted). Lean accepts only with standard axioms and no sorry.
- P1.6 PIN: statements + table pin behaviour: for >= 90% of the 180 real functions, no wrong realisation (single-site mutant that really differs from the original on a fresh pool) passes all statements and the table.
- P1.7 Lean proves at least: model totality, "result = term" and swap statements, and table cases, for the numeric core subset; report the share of statements proven (no pass line on the share).

M2 concept graphs
- P2.1 Re-realise: for every graph where the builder realised the concept (real: built functions; long2 repos; toy programs; effect programs), expanding the cuts gives a program that matches the original on fresh inputs (and trace for effects): 100% of realised concepts. 5 real functions are open (can't) and are reported, not counted as pass.
- P2.2 Every cut passes the cut check: the expansion reproduces the concept's own table.
- P2.3 Sets exist, with TRAIN / HELD-OUT split: real (180), long30, long100, toy (sizes 3-25 train, 26-40 held-out), effect programs; sample_graphs.json exists; GRAPH_FORMAT.md exists.
- P2.4 Structure honesty: the report says which graphs get their structure from a black-box rebuild (real) and which from the known generator tree (toy, long2): the re-realise test is a check of the pipeline there, not a discovery test.
