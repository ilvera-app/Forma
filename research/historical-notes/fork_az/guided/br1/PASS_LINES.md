# BR1 pass lines (written BEFORE any result, 2026-12-08)
Scope: units are one-argument JS functions (store: 12,395 pieces). Real evidence = repo tests, README/JSDoc examples, d.ts, doc sentence, parsed as TEXT only (TypeScript parser); expected values by my safe literal evaluator; units run only in the prove2-style sandbox runner (node --permission, no writes, no child processes, cleared env).
H1 harvest: counts only (no pass line). Honest split: exact (checkable input->output or throws) / weak (truthy, falsy, not-equal) / descriptive (doc sentence, types, call only).
H2 extraction check: the stored ORIGINAL unit must reproduce >= 90% of the exact one-argument test items I extracted (else extractor or version differs; failing items are dropped from the loop and counted).
L1 real-human end to end (targets: stored functions with >= 1 exact one-arg evidence item, library has a repo clone; strict removal of the target's library family; name words as wish): REAL-QA success (answers only from the target's own evidence, else "I do not know") at the same gate >= 0.5 x the same engine with the SIMULATED human on the same targets. Both reported, never merged.
L2 leak test: with the target's name words deleted AND copies removed, success changes <= 3 points; shuffled evidence (another target's) success <= 2%.
I1 identifiability (tests alone): for >= 50% of targets with >= 3 exact items, the set of candidates passing ALL evidence contains a judge-correct piece; judge-correct share of that set is reported. Evidence kinds compared with intervals over targets.
V1 value signal: among candidates tied on all old probes (pool 631 + battery) and differing on the wide judge, "passes all repo tests" must predict judge-correct with precision >= 70% and beat "fails some test" by >= 20 points, over >= 20 targets; otherwise reported as not shown.
R1 hand check of 20 examples: >= 80% of harvested items judged real by me.
Any miss is reported as FAIL.
