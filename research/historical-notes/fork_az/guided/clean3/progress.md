# CLEAN3 progress (checkpoints)
## 07:55 checkpoint 1
- Read CLEAN2 report+code, PROVE2 trust/export, DERIVE1 interpreter. PASS_LINES.md written first (07:45).
- Step 1a done: quarantine A = 95 twin-claim pieces (reproduced CLEAN2's 70 split classes / 95 exactly) + 11 slow (c0018/133, c0019/* prime functions, c0120/80) = 106. New file quarantine_clean3.json. Delivered 13,759 -> 13,653.
- Built: gen3.py (adversarial strings 1,891 incl. whitespace kinds, unicode/surrogates, numbers-as-text, very long up to 200k, structures, magic keys; literal-aware strings per unit; 85 typed values), mutgen.js (code mutants by AST position: plain operators/constants/strings/methods/regex/conditions/statements + "edge" realistic bug models: ASCII-only trim/case, split('') vs code points, parseInt radix, Number vs parseFloat, |0 vs floor, === vs ==, \s vs ASCII ws, ...), mutrun.js (exact-copy control per unit), aud.js/aud_run.py (audit vs original), sw_run.py (store-wide node + interpreter runs).
- Running: mutant run, 194 units, 1,441 mutants (+194 controls), sets OLD (= PROVE2's exact T2 inputs per unit), ADV, LIT, HOLD (referee: conf1+conf2 strings + new random), TYPED.
- Next: store-wide node+interpreter on 1,000 fresh inputs (two witnesses), draw audit sample, fetch originals, audit.
## 08:45 checkpoint 2
- Mutant run done: 194 real units, 1,422 mutants run (19 failed to load), 843 are real faults on strings (579 show no string difference anywhere: equivalent or unreachable; 33 of them differ only on typed values).
- Catch rate on real faults: OLD (PROVE2's exact inputs) 94.7% [92.1, 96.8]; NEW alone 96.9%; OLD+NEW 98.7% [97.5, 99.5]. Hard faults (OLD sees them on <=3 inputs, n=98): OLD 54.1% -> OLD+NEW 88.8%. Faults the referee HOLD misses (n=35): OLD 28.6% -> OLD+NEW 100%. Edge (realistic bug models, n=124): OLD 87.1% -> 97.6%.
- Controls: 2 of 194 exact copies flagged (1 = timing on a 200,000-char input near the 1.5 s per-call limit; 1 = real hidden state in the unit: global regex lastIndex leaks between calls). S2c (0 false alarms) FAIL as written.
- Running now: store-wide node run then interpreter run (13,653 delivered units x 1,000 fresh inputs).
## 09:30 checkpoint 3
- Store-wide runs done (13,759 units x 999 fresh inputs, node and interpreter).
- Two witnesses: A (original agrees, PROVE2 T2 match) 11,489 = 84.2% of delivered after quarantine A (13,653); B (interpreter reproduces node exactly on all 999 inputs) 12,502 = 91.6%; BOTH (trusted-2, "W2") 10,600 = 77.6%. 92 units where the interpreter fully runs but disagrees (mostly magic keys like constructor/__proto__ and Math.random use) -> not W2.
- Twin claims on the new adversarial set (gen 2): 1,207 clean classes checked, 26 split (reverse on emoji, isAlpha/isAlphanumeric on unicode, isUrl, isNumeric, isDigit), 39 delivered minority pieces = 0.29% of delivered.
- New file trust_clean3.json (levels W2/W1/W0/Q + twin_claim_split_gen2). Audit sample 1,150 units / 705 packages (TR2 700, A-only 250, T1-vacuous 100, other 100) running now vs original packages.
## 10:45 final
- Audit 1,150 pieces vs original: trusted-2 0/699 wrong; store estimate 0.07% vs original + 0.29% broken twin claims (new adversarial set) = 0.36%. Trusted-2 = 10,600 (77.6%). Honest upper bound for trusted-2 0.19% (pess. 0.25%), naive 0.100%. PROVE2 huge family 0 -> 80/100. LIFT1: three-method agreement 5,280 pieces (38.7%); its difference finder adds 0 on current twin claims. REPORT.md write refused: full report in hand-back.
