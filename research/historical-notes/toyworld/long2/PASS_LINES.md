# long2 PASS LINES (written before the final runs; never changed)
Setup: same as long1 (repo of N functions that call each other, N = 10, 30, 100, 300; 110 edits in a chain; same seeds 11/12 as long1 where possible), BUT the builder gets NO call hint.
Library = every already rebuilt function with a lower id. A behaviour ranker (trained on TRAIN repos with seeds 21-25 only) picks 5 of them (second try: 15). The builder may call none of them (inline).
Dependents after an edit are found from behaviour (answer changes on 64 probes per function + calls/links of the NEW system code), not from the old call graph.
Judge (separate from the builder, as in long1): looks at every function that truly can change (old call graph + new call graph, ground truth) with fresh random inputs + edge sets + prover; full recheck of the whole repo every step at N = 10, 30 and every 10 steps + the end at N = 100, 300.

L1. WRONG: 0 wrong functions after EVERY step (initial rebuild and each of >= 100 edits) for each N in 10, 30, 100, 300 (judge over all truly affected functions).
L2. System never misses: no wrong function outside the set the system itself checked (sysMissed = 0 at every step), and no wrong found by a full recheck (0 disagreements).
L3. Built: at the initial rebuild >= 85% of functions are built at every N, and N=300 within 5 points of N=10.
L4. Edits: >= 100 edits applied at every N; refused ("can't") <= 10% at every N; a refused edit never leaves a wrong repo.
L5. Cost: MEDIAN per-step system cost (ranker + behaviour check + rebuild + validation, ms CPU) at N=300 <= 3 x the same at N=10.
L6. Must-fail control: 5 subtle errors planted at early steps in a control run at N=30 and at N=100: 5/5 caught at their own step (10/10 total).
L7. No-hint check: the run code never reads the old call graph for the builder or for the system's dependents search (only the judge and the "old system" oracle do); reported: share of old call edges kept, new edges, functions that call nothing the old code called.
L8. All numbers come from scripts; every WRONG (if any) is shown with an example input/output. Failures are reported as failures.
