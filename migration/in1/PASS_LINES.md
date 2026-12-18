# IN1 PASS LINES (written before the final run)

1. Every suspected bug in the export has a real input, the real output of the original library code, and a reason.
2. Every violated fact was hand-checked against source/README. Each gets one verdict:
   REAL-INSIDE (bug inside intended domain), REAL-OUTSIDE (bad behaviour on garbage input), DESIGN (looks intended), FALSE-ALARM (my spec was wrong).
   A violated fact with no verdict = FAIL.
3. Precision is reported honestly: false alarms are counted, not hidden. No rounding a failure into a pass.
4. All 20 libraries get an intent file (domain, facts with source+confidence, bugs as intended differences).
5. Library's own tests (minimist, leb128, parse-link-header, ngeohash) are run; failures would be listed.
6. Re-run command works from a clean shell and gives the same counts (fixed seed).
7. Limits stated: fuzz is not proof; facts are my reading of docs; 181 functions are covered via their public entry points only.
