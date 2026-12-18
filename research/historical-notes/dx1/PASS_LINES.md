# DX1 PASS_LINES (written BEFORE the final numbers; never changed after)

DX1 is a DIAGNOSIS, not a build. The lines are about COMPLETENESS and HONEST MEASURING, not about a score.

Fixed setup
- Test items = the 1000 "sampling proxy" items (same pick as f1/lib/sampproxy.py: 250 per size bucket, order seed 77). Open concepts = the failed roots of the 12-layer loop (22 roots) and the concepts under them.
- Net = f1/runs/big_kl1_aug.pt, K 96, R 4, temp 1, 6 visible rows (same loop as sampproxy). Exact checker = f1/lib/checker.ts (fits all rows, then fresh-input check against the true program: "correct" = fits all rows and not "over").
- Held-out programs are used for diagnosis only. Nothing is trained on them. The scorer in part 4 is trained on other items (gpu2/data/f2_201.jsonl), never on the 1000 proxy items.
- Limits: 1-2 processes, idle priority, 2 threads, free RAM > 4 GB (node-only jobs > 3.5 GB), no GPU, no money.

D1 CEILING (every open/failed concept classified)
- D1a: all 1000 proxy items classified: in vocabulary yes/no; smallest program found; table ambiguity (a different program fits all rows but differs on fresh inputs) yes/no/unknown. Unknown is allowed but must be COUNTED and named (not rounded into "solvable").
- D1b: every one of the 22 failed roots of the 12-layer loop is classified (true body in vocabulary? inlined size? uniquely determined by its full table? solved by the no-AI search? by the net?). 22 of 22 get a row in the table, or the report says which ones it could not classify and why.
- Output: counts of solvable / ambiguous / impossible / unknown.

D2 WHERE IT BREAKS (oracle parts, one at a time, same items, same seeds)
- Each ablation is measured on >= 300 items (we use 400: first 100 of each size bucket of the proxy pick), same items for all.
- Variants: base; true top op; true cut (tokens down to depth 1 and 2); one hole (all true but the largest subtree); one random hole; 12 rows visible; all rows visible; 4x samples; 16 rounds.
- Output: solved share per variant, lift against base with a plain noise note (binomial standard error of the share, about 2.4 points at n=400), and which part is the bottleneck.
- A lift smaller than 2 standard errors is called "no lift", never "partly".

D3 STRONG NO-AI BASELINE
- Bottom-up enumeration with observational equivalence over the same vocabulary (old tokens, lambdas map/filter, fold by templates). Solved share by size bucket at 0.6 s, 2 s, 10 s per item, against the net (about 0.6 s per item).
- Honest limits named: fold only by templates; lambda sources small; entry cap.

D4 EXECUTION-GUIDED PROTOTYPE
- A scorer (trained only on other items) ranks existing values (sub-programs with their output vectors on the rows) against the target; search builds new values only from the top-ranked ones, widening. Compared at EQUAL time with D3 (same engine, no scorer) and with the net, on the same items.
- A result is a PASS of the prototype idea only if guided > unguided by more than 2 standard errors at equal time on >= 300 items. Otherwise it is reported as "no gain shown".

Report rule: Summary of 10 plain lines says CLEARLY what the bottleneck is and which core change it implies. Every failure stays a failure.
