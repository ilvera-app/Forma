# CLEAN5 pass lines (written 2026-12-10 12:40, BEFORE any CLEAN5 result)
Owner's line (fixed): stored knowledge at most 0.01% wrong (99.99% right), proven internally. Each step says plainly if it is met.

Words as in CLEAN4. "trusted part" = level W2 in clean4/trust_clean4.json (10,495 pieces). New file only: clean5/trust_clean5.json. prove2/, clean3/, clean4/ files are never changed.

## Step 1: fix the slow rule
- New rule: when one side times out on an input and the other does not (or one side's whole input set runs over its budget), the SAME process re-times BOTH the original and the stored piece on that input, 3 rounds, alternating which goes first, 10 s cap per call. "Too slow" (wrong) only if in ALL 3 rounds the stored piece takes > 2 s AND more than 2x the slowest original round. If both sides hit the cap, or the times are within 2x: not wrong (same speed). The answers on that input are compared too when both finish.
- S1a PASS if all 7 CLEAN4 "slow" pieces get a re-judged verdict under the new rule (fetch originals again), reported one by one.
- S1b PASS if the new rule gives 0 slow false alarms on exact copies (CLEAN3's 194 control copies vs their source, on all long inputs, 3 rounds).
- A piece judged wrong by the new rule stays wrong. CLEAN4's count (8) is NOT changed in clean4/; the re-judged count is reported apart.

## Step 2: better inputs ("NEW5")
- NEW5 = per-function difference inputs built only from the piece's own code: constants and literals and their edges (neighbours of numbers, every prefix/suffix of short literals, literal joined with each unicode class), characters of regex classes and their just-outside neighbours, plus fixed unicode classes (regional indicators / flags, ZWJ sequences, combining marks, final sigma, Turkish dotted/dotless i, lone surrogate halves, fullwidth, titlecase, ligatures, astral digits). The generator is written BEFORE looking at which CLEAN3 seeded faults it catches.
- Census check C5 = ADV + LIT (CLEAN3) + FRESH 1000 + NEW5. The conf1/conf2/HOLD pools are NOT in C5; they stay an outside referee.
- Measured on CLEAN3's seeded faults that the OLD check misses. Denominator as CLEAN3 (old-missed faults found by ADV/LIT/HOLD) and also widened by anything NEW5 finds.
- S2a PASS if C5 catches >= 95% of the CLEAN3-defined set (the 45), point value. Also reported: lower 95% end, and the widened set.
- S2b (overfit check) a NEW batch of seeded faults (new seed, units not used by CLEAN3) run after NEW5 is frozen; reported as the held-out catch rate. PASS if held-out point >= 90%. If NEW5 is changed after looking at the 45, it is written below with the time, and only the held-out number counts for the bound.

## Step 3: census of the trusted part
- Every trusted piece (10,495), or as many as fit in the time box, against its ORIGINAL package (public npm tarballs, deleted after), C5 inputs, new slow rule, under node --permission. Order: never-audited pieces first.
- Every piece that differs from the original on a string, is too slow by the new rule, or is flaky is WRONG and goes to Q5 in clean5/trust_clean5.json. No found error is dropped.
- C1 PASS if >= 90% of the trusted part gets a full census result. Pieces with no result are not counted as clean and do not stay in the post-census trusted part ("W2 not censused" is its own level).

## Step 4: honest error rate of the post-census trusted part
- Post-census trusted part = censused, clean pieces. Method: k wrong found by the census with catch rate c (held-out, lower 95% end as pessimistic); largest number of faults F still consistent (p >= 0.05) with finding k, then missed = F - k; rate = missed / size. Twin claims, hidden state and the silent 14% are reported apart, not hidden.
- B1 PASS if the pessimistic upper bound <= 0.1%. Owner's line B2 PASS only if the pessimistic upper bound <= 0.01%.

Never round a failure into a pass. Lines are not changed after results; any later change is written below with its time.

## Later change (12:58, after the first catch result on CLEAN3's 45, before any held-out or census verdict)
- Result that triggered it: on CLEAN3's 45, C5 v1 caught 30. 7 of the 45 are NOT real faults: all 7 mutants of c0036/74 differed from the source only on one 200,000-char input in CLEAN3's run (a time-out at the 1.5 s cap), and none differ on a re-run. So the real CLEAN3 set is 38, and v1 caught 30/38 = 0.789. The 8 misses are caught only by the HOLD referee, on "realistic text" inputs (URL inside a sentence, '&#x1F600;', '37m', multi-line text).
- Change: NEW5 v2 adds generic parts (not the referee's inputs): unicode in encoded form (HTML entities, \u escapes, %-bytes, ANSI codes), numbers glued to the piece's one-char literals, literals inside sentences / quotes / lines, and a per-piece random token mix (literals + numbers + structure tokens + unicode, joined by separators). Cap 600 -> 900.
- Because v2 was shaped after seeing the 45, the CLEAN3-set number is now "tuned" and only the HELD-OUT batch (run after this change) counts for the bound. The census restarted with v2; the 304 census rows made with v1 (12:54-12:58) are kept apart in out/v1partial_census_A.jsonl and not used.
