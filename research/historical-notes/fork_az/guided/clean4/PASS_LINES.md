# CLEAN4 pass lines (written 2026-12-10 10:30, BEFORE any CLEAN4 result)
Owner's line (fixed): stored knowledge at most 0.01% wrong (99.99% right). Each step also says plainly if that line is met.

Words as in CLEAN3. "delivered" = not quarantined by PROVE2 and not by CLEAN3 quarantine A (13,653). "trusted part" = CLEAN3 level W2 (10,600) minus anything CLEAN4 removes. New file only: clean4/trust_clean4.json. prove2/ and clean3/ files are never changed.

## Step 1: adversarial set on ALL twin classes
- Run every delivered member of every twin class (classes.json of CLEAN3, all 1,346 classes, not only the 1,207 "gen-1 clean" ones) on the FULL adversarial set (all gen3 strings incl. the very long ones, ~1,891) plus the literal strings built from the code of every class member (union per class). Split = two delivered members differ on some string.
- T1 PASS if at least 99% of classes with 2+ delivered members get a full result, the split list is written, and trust_clean4.json drops the twin claims of every split class (and marks minority pieces). Owner's line for twin claims: FAIL unless a proof exists (a finite census cannot show 0.01%).

## Step 2: more audits of the trusted part against the ORIGINAL
- New random sample (new seed) of ~2,500 trusted pieces never audited before (not in CLEAN3, PROVE2 3b, CLEAN2 audits), against the original package, with the CLEAN3 new inputs (ADV + LIT per piece) + new random strings.
- Bound with exactly CLEAN3's step-4 honest method: effective audits = new audits x 0.756 (pessimistic 0.628) + earlier audits at their measured rates; Clopper-Pearson upper 95%.
- A2a PASS if the honest point upper bound for the trusted part is <= 0.1%. A2b (pessimistic version) PASS if <= 0.1%. Any wrong piece found counts in k (never dropped). A piece with no result does not count as a clean audit. Owner's line A2c (<= 0.01%): expected FAIL.

## Step 3: hidden state and environment
- Every delivered piece: same inputs called twice, in reverse order, interleaved with other pieces, compared with the CLEAN3 run from another process; snapshot of builtin prototypes/globals before and after; a timezone run and a locale run.
- E1 PASS if at least 95% of delivered pieces get a full result. E2 PASS if the known case c0002/249 (global regex lastIndex) is caught (positive control). E3: every piece that fails is removed from the trusted part in trust_clean4.json (counted and listed). No threshold on how many fail: the number is reported as is.

## Step 4: oracle for the "original silent" pieces (CLEAN3 T1_vac, 1,932)
- Witness kinds, reported apart: (a) LIFT1 lifted IR exact (an internal second program, NOT an outside oracle); (b) original informative on typed values and equal; (c) package test files in the tarball pass with the original AND with the stored piece, and fail with a broken stand-in (tests run only under node --permission).
- O1 PASS if at least 25% of the silent pieces get an OUTSIDE witness (b or c). Reported also with (a).

## Step 5: self-proving loop estimate (no pass line; numbers only)
- Share of the store with three agreeing methods, and the cost (audits, checks) to reach 0.01%. Owner's line judged FAIL unless reached.

Never round a failure into a pass. Lines are not changed after results; any later change is written below with its time.

## Later change (11:15, after first partial results, written before the full step-3 result)
- The positive control c0002/249 (global regex lastIndex) was NOT caught by repeat / reverse / interleave / other-process on string inputs: its state only leaks when a call stops part-way. Added one more check ("poison" run: before every input the piece is called with values that make it throw part-way). E2 will be reported twice: by the original checks (FAIL if missed) and with the added check.
