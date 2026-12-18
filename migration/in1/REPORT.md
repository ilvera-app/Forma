# IN1: intent specs + bug finding in the originals (2026-11-27)
(Written by a helper agent; saved by the main session. Main session reproduced tinyduration: parse("P1M2Y") -> {"months":1}, parse("PT1H2D") -> {"hours":1}: text silently dropped, README says invalid strings throw.)
## Summary
1. 139 intent facts over 20 libraries, each with a source (README, d.ts, own tests, callers, reference oracle like npm semver / Node MIMEType / real bash, general law) and confidence.
2. 23 facts violated; hand check: 8 real bugs inside the intended domain, 9 real bad behaviours on garbage input, 2 design choices, 4 false alarms (precision 74%).
3. Best real bugs: tinyduration parse accepts invalid strings (regex not anchored); shell-quote quote->parse of "*" gives a glob op; compare-versions satisfies("1.1.1","1.x") false; jsesc hex numbers "0x-3"; jsonpointer get(obj,"/constructor") leaks Object; querystringify empty key swaps key/value; ngeohash pole neighbours.
4. Libraries' own tests all pass (790 assertions).
5. Export in in1/intent/<lib>.json (in1-intent-v1): intended domain, facts, bugs = intended differences for the gate/prover.
Limits: fuzz, not proof; facts are a reading of docs (4 false alarms).
