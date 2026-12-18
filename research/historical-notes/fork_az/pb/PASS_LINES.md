# PB pass lines (written BEFORE any PB number; seen: PLAN, e3 report, R1, R4 H1, night2/b + night3/b reports and scripts)

Question: can the arena learn BY ITSELF (no human labels) to rebuild held-out real functions better than a frozen memory?

Setup
- Memory = 2,447 real one-text-input functions (night2/b). Held-out = the SAME 240 targets, k=20 examples, same ~1,400 unseen inputs,
  same REBUILT rule (>=99% of all unseen and >=95% of informative unseen), STRICT removals (night3/b job3.json: family, deps, repo, author, near copy).
- Arena makes its own tasks: pipe f.g, fallback, wrap (constant text before/after), input/output mutations of pool functions. Hidden witness known.
- GATE (exact): deterministic (2 runs same), not throw-all / not constant / not identity-like, enough distinct outputs, behaviour not equal to any pool/library function,
  NOT solved by the cheap solver (single piece + affix) but solved by the full solver, sandbox-safe.
- Solver = night2/b BUILD search (copied; pb/psearch.js). Success = REBUILT rule on the ~1,400 unseen inputs of the task.
- Success -> NEW piece in memory (the found program, cost like one piece) + policy counts (pieces, chain pairs, predicates) used as a tie-break among equal-cost programs and as proposer weights.
- Leak control: every new piece / success record carries its provenance (all pool functions inside it, including the hidden witness).
  For target t only pieces and policy counts whose provenance does NOT touch t's removed set are used. Checked by a script (must report 0 leaks).
- 3 rounds. Evaluate on the 240 after round 0 (frozen), 1, 2, 3.

Controls (equal memory growth / compute)
- FROZEN: no rounds.
- RANDOM-LIB: same number of new pieces per round, random compositions (same kinds, no gate, no solving, no policy).
- SHUFFLED-CREDIT: the round-3 library, but policy counts permuted across pieces.

Pass lines
- L1 (main): round-3 rebuilt >= frozen + 5 points (12 of 240) AND paired 95% interval over libraries (bootstrap) excludes 0.
- L2: round-3 learned > RANDOM-LIB (paired, difference > 0 with interval above 0).
- L3: learned > SHUFFLED-CREDIT at round 3 (difference > 0).
- KILL: round 1 minus frozen <= +1 point (<= 2 targets of 240) -> stop, report FAIL.
- L4 (hand check): >= 70% of the targets gained over frozen are not a hidden copy / relative (checked by reading the program and the pieces).
- L5 (health): task diversity per round does not shrink (distinct witness kinds, distinct pieces used, new fraction) - reported, gate on vs off only if time.
Anything short of L1+L2+L3+L4 is reported as FAIL, not "partly".
Sanity: frozen BUILD must be close to night3/b strict BUILD (72/240 = 30.0%).
