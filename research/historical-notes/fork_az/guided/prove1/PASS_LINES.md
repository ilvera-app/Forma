# PROVE1 pass lines (written 2026-12-08 BEFORE any PROVE1 number)

Goal: an internal verification layer, and an honest measure of the real error rate of what the system stores as knowledge.
"Fact" kinds: unit (function + fingerprint), equivalence claim (two units same behaviour), intent entry, verified composition/macro, law/rewrite rule, learned-model claim.
Trust levels: T0 recorded (fingerprint replays), T1 widened (fresh inputs, breaker stream, edge battery, determinism/state/env checks), T2 differential vs the ORIGINAL on widened inputs, T3 proved (exhaustive on finite domain, SAT/bv_decide, Lean).

## A. Audit (independent, different method, fresh inputs)
A1. Audit sample: >= 1,500 random G2 units + all 243 python units + a sample of old-pool units. Sample is random, seed fixed, no cherry picking.
A2. A unit counts as BAD if any of: (a) fresh-process replay does not reproduce the stored fingerprint, (b) output changes with input ORDER, (c) changes with TIME zone, real clock or real random, (d) calling twice in a row differs (state), (e) differs from a unit with the SAME fingerprint on fresh inputs (copy/twin claim is false), (f) differs from the ORIGINAL package on fresh inputs (where the original can be obtained).
A3. Report error rate = BAD / audited with Wilson 95% interval, before and after fixes. Classes of errors listed with counts and 5 hand-read examples per class.
A4. PASS line for "99.99%": observed bad rate after fixes <= 0.01% AND upper 95% bound <= 0.1% on the audited set. I expect NOT to reach the upper bound 0.01% with a sample (needs ~30,000 clean units); I will say so.
## B. Mutation test of the verifier
B1. >= 3,000 planted faults in 4 families (off-by-one / changed constant / comparison flip; dropped guard; state-dependent (changes after N calls); flaky/time/random dependent). Oracle: a 20x bigger independent input set labels each fault as "really differs" or "no input found" (the latter are NOT counted as misses, reported separately).
B2. Per tier (T0 recorded probes only; T1a +edge battery; T1b +fresh/breaker stream; T1c +repeat/order/env checks) report miss rate with Wilson interval.
B3. PASS: final combined verifier miss rate <= 0.1% on faults that differ on the oracle (upper 95% bound reported honestly; with n faults per family the bound is ~3/n), AND false-reject rate on the audited good units <= 2%.
## C. Pipeline
C1. Trust-level assigned to every audited unit; only units at the required level feed training/search (rule coded in trust.py).
C2. Nightly self-check: one round <= 25 minutes, resumable, rotating slice, hash-chained log, alert on regression; shown running at least 2 rounds + one forced-regression test that must raise an alert (control).
## Controls
- Planted-fault controls: unmutated copies must be accepted (false-reject measured). 
- Audit method control: the audit run on the planted-fault units must flag them (that is B).
- Seeds fixed. No pass line is moved after a number.
Any miss is written as FAIL with the number.
