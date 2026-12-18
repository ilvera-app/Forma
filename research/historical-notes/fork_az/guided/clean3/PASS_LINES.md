# CLEAN3 pass lines (written 2026-12-10 07:45, BEFORE any CLEAN3 result)
Owner's line (fixed): stored knowledge at most 0.01% wrong (99.99% right). Every step below also says plainly whether the owner's line is met.

Words: "store" = the g2 JS units (14,871). "delivered" = not quarantined by PROVE2 (13,759). An ERROR is a delivered piece that, on a valid input (a string), (a) gives another answer than the ORIGINAL npm package, or (b) is too slow (over the time limit where the original is not), or (c) gives a different answer on a re-run, or (d) breaks its twin claim (differs from a class mate on a string).

## Step 1: quarantine + fresh audit
- Quarantine A (asked): the 95 twin-claim pieces (CLEAN2 an5 rule) + the 11 slow pieces of CLEAN2's audit. Written as a NEW file clean3/quarantine_clean3.json; nothing in prove2/ or other folders changes.
- Fresh audit: a NEW random stratified sample (new seed) of the delivered store after quarantine A, against the ORIGINAL package, on inputs no earlier step used (new adversarial strings + new random strings).
- S1 PASS if the weighted error estimate after quarantine is at most 0.5% (half of CLEAN2's ~1%) AND its upper 95% bound is at most 1.5%. Owner's 0.01% line is judged separately (expected FAIL: a 600-piece audit cannot show 0.01%).

## Step 2: stronger checks (adversarial inputs) on seeded faults
- Seeded faults = code mutants of REAL units (operators, constants, string literals, methods, conditions, regex flags, removed statements), ~6 per unit, about 200 units. A mutant counts as a REAL fault only if some string input (from any source) shows a different answer.
- OLD checks = exactly the inputs PROVE2 used for that unit (probes + that unit's T2 batch strings). NEW = adversarial generator (boundary strings per type, literal-aware strings from the unit's code, unicode/surrogates/whitespace kinds/very long). HOLD = independent inputs (conf1 + conf2 string pools + a new random set), used only as the referee.
- Main number: of the faults the referee HOLD finds, the share OLD finds vs OLD+NEW finds (HOLD is independent of both).
- S2a PASS if OLD+NEW catches at least 97% of HOLD-found faults. S2b PASS if NEW adds at least +5 points over OLD on all real faults. S2c PASS if the false alarm rate on unmutated units is 0 (same code, re-run).
- Typed inputs (numbers, arrays) are reported apart: stored claims are about strings only.

## Step 3: two independent witnesses
- Witness A = the ORIGINAL package run under node --permission agrees (PROVE2 T2 "match", informative). Witness B = the DERIVE1 interpreter (own tree-walker, the unit code is parsed, not run by V8's own control flow) reproduces the stored node answers exactly on ALL fresh inputs. Trusted-2 = A and B. For twin claims: class mates agree on two independent input makers (conf pools AND the new adversarial set).
- Report: share of delivered store that reaches trusted-2, and the error inside it from a fresh audit against the original.
- S3a PASS if trusted-2 holds at least 50% of the delivered store. S3b PASS if the audit inside trusted-2 finds 0 errors.

## Step 4: statistics
- Count clean audits honestly (only audits with checks of known catch rate; weaker audits counted at their measured catch rate). Give the exact upper 95% bound (Clopper-Pearson) on the error of the trusted part.
- S4a PASS if the trusted part can claim at most 0.1% (upper 95% bound <= 0.1%). S4b (owner's line) PASS only if the upper 95% bound <= 0.01%.

Never round a failure into a pass. Lines are not changed after results; any later change is written below with its time.
