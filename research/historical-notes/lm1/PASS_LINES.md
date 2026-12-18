# LM1 PASS_LINES (written 2026-11-25 BEFORE any final run; never changed after)

MAIN GOAL (owner correction): the LM is an OFFLINE TEACHER. At test time OUR net runs alone (no LM). Run-time LM numbers are an upper-bound reference only.

Setup (fixed)
- LM: Qwen2.5-Coder-1.5B-Instruct (GGUF, CPU, llama.cpp server, Idle priority, 4 threads, one process). Prompt = function name + types + 8 example rows. NO source code.
- Teaching items: TRAIN repos only (data_night/out/train.jsonl, real fn/plain items, simple types, no throwing rows, >= 16 recorded rows). The LM sees 8 rows.
- A taught program is KEPT only if: LM JS -> our translator -> our language (type + vocabulary check) -> fits ALL recorded rows (>= 16, the LM saw 8) on the exact checker. (Train repos cannot be re-run, so no fresh-input check there; this is a limit and is stated.)
- Kept programs -> training arrays (lm1/build_data.py) -> fine-tune of the mg2 net (same recipe as mg2/m2train: old-item replay + KL to the old net).
- TAUGHT net = fine-tune with the LM data mixed in. CONTROL net = same recipe, same steps, same seed, same replay, WITHOUT the LM data (its share goes to the normal new data).
- Tests (no LM): (a) proxy 400 items (dx1/data/items400.jsonl, K 96, R 4); (b) never-solved: dx1/data/roots_failed.jsonl; (c) real migration: the 40 mg2 items (35 functions + 5 deps) with the mg2 realiser, exact check vs the REAL function.

Lines
- L0 YIELD: at least 25 distinct kept (checker-accepted, distinct tree) taught programs. If fewer: the comparison is called INCONCLUSIVE (too little data), never a pass.
- L1 WRONG 0: no function claimed on the real migration items that the exact check against the real JS refutes; no taught program that fails a recorded row.
- L2 REAL (main): TAUGHT net rebuilds at least 2 more of the 40 real items than the CONTROL net (a difference of 0 or 1 = "no lift"). Counted by the real exact check.
- L3 NO FORGETTING: TAUGHT proxy-400 correct share >= CONTROL share minus 2.4 points (one binomial standard error at n = 400).
- L4 NEVER-SOLVED: TAUGHT net solves at least 1 more of the failed roots than CONTROL (else "no lift").
- L5 REFERENCE (no pass/fail): LM at run time (no repair, then with our repair) on the 40 real items and on proxy items; rebuilt counts, tokens/sec, seconds per item. Labelled "upper bound with LM in the loop, NOT our product".
- A lift smaller than the stated threshold is "no lift". A failure is never rounded into a pass.
