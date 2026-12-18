# CLEAN5 progress (checkpoints)
## 12:45 checkpoint 1
- Read CLEAN4 REPORT/PASS_LINES/progress/code/trust file, CLEAN3 REPORT, LIFT1 REPORT. PASS_LINES.md written first (12:40).
- Written: gen5.py (NEW5 per-piece difference inputs from the piece's code + UNI5 common unicode classes; frozen before any catch result), aud5.js (census check with the FIXED slow rule: re-time both sides 3 rounds in the same process), aud_run5.py (census driver; 2 workers claim chunks), mut5.py / an_mut5.py (seeded-fault catch rates), an_census.py (census table + bound), ctl_run.py (slow rule on 194 exact copies + 3 planted cases).
- Step 1, the 7 CLEAN4 "slow" pieces re-run with the full C5 check: all 7 match the original on every input; no time-out on either side this time, so the new rule had nothing to re-time. CLEAN4's own 3-round re-time (clean4/out/aud_slow.jsonl) shows both sides equally fast or equally slow. Under the new rule: 0 of 7 are wrong.
- Census order: 10,495 trusted pieces; 4,521 never audited go first, then 5,974 audited before.
- Running (BelowNormal): ctl_run.py (slow-rule controls), mut5.py old45 (C5 on CLEAN3 mutants). Next: census worker A, then held-out mutants, then census worker B.
## 13:46 checkpoint 2
- Slow rule controls (ctl_run.py): planted "stored 3 s" piece caught (5 of 5 re-timed inputs slow); planted "original slow" not flagged; 194 exact copies: 0 false alarms (but none of the copies hit a time-out, so the re-time path was only exercised by the planted piece; a planted 1.9 s vs 2.1 s case did not run as meant because the sandbox freezes Date.now - redo with a real clock is pending).
- CLEAN3's 45: C5 v1 caught 30. 7 of the 45 are NOT real faults (c0036/74: CLEAN3 saw one difference on a 200,000-char input = time-out artifact; re-run shows none). Real set 38: v1 caught 30 (0.789). NEW5 changed to v2 at 12:58 (written in PASS_LINES); census restarted with v2.
- HELD-OUT seeded faults (new seed, 192 new trusted units, 1,663 mutants, 977 real faults; NEW5 v2 frozen before): C5 catches 99.5% of all real faults (OLD 95.6%). On faults OLD misses (CLEAN3 definition) C5 catches 38/40 = 0.950 (95% low end 0.851); widened 41/43 = 0.953. 0 false alarms on 192 copies. 3 of the catches hit only one long input; re-check pending (could be time-outs).
- Census (v2, 2 workers): 3,360 of 10,495 with a row; 3,344 full; WRONG so far: 0.
## 15:10 checkpoint 3
- CENSUS DONE (2 workers, 12:59-15:07): all 10,495 trusted pieces got a row; 10,437 full results (99.4%); 58 no full result (41 vacuous, 10 crash, 7 load error) -> level W2u (not trusted).
- WRONG: 1. c0075/78.js @cospired/i18n-iso-languages toAlpha2: original 'aar' -> 'aa', stored -> undefined (12 LIT inputs). Cause: the extractor turned the code table into a detached Array method `([...])["forEach"]`, so codes.forEach runs on a plain object and fills nothing; every 3-letter code gives undefined. Old audits missed it (random inputs are never valid codes). A store-wide scan for the same pattern: 133 pieces have a detached member, only this one is an array method; the rest are object-literal methods and all passed the census.
- Held-out re-check (verify_long.py): 2 held-out "catches" were time-out artifacts (no difference, not slow when re-run) -> removed; 3 were real slow faults confirmed by the new re-time rule. Held-out C5 on old-missed faults: 36/38 = 0.947 (low 0.843); widened 39/41 = 0.951 (low 0.854).
- trust_clean5.json written: W2 10,436 / Q5 1 / W2u 58 / Q4_rejudged_ok 7 (others as CLEAN4).
## 15:25 final
- Slow rule: planted real-clock cases right (P2 stored never finishes: caught; 1.9 vs 2.1 s and 1.98 vs 2.02 s: not wrong; original slower: not flagged). In the census the re-time ran on 4 pieces (old false-alarm pattern, one side just over 2 s on 100k-400k char inputs): all same speed, not wrong.
- CLEAN3's 38 real old-missed faults with v2 (TUNED, for information only): 34/38 = 0.895; misses c0041/91 x3, c0120/81.
- Bound (an_census.txt): k=1 in 10,437 censused; post-census trusted part 10,436; missed <= 1 (point, c=0.947) = 0.0096%, <= 2 (pessimistic, c=0.843) = 0.019%. B1 PASS, B2 (owner 0.01%, pessimistic) FAIL.
- REPORT.md write refused: full report in the hand-back. Nothing running; all tarballs/work dirs deleted.
