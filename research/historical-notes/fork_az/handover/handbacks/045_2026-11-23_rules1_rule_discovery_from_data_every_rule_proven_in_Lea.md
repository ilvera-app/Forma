time: 2026-11-23T20:23:11.660Z
source: agent-ae65475589b4be2d9.jsonl
(helper output, saved verbatim; not owner text)

# rules1: rule discovery from data, every rule proven in Lean (2026-11-23)

Final `check.py` prints SUMMARY FAIL because pass lines P6, P7 and P8 fail (see the pass-lines table). `PASS_LINES.md` was not changed after the runs.

## Summary
1. I enumerated small terms with variables over 21 ideas (up to 5 nodes). That is 37,830 terms, grouped by behaviour on 400 inputs with edge values (-0, NaN, ±Inf, "", control characters, empty lists), which gave 11,025 classes.
2. 1,183 rules were proposed as `l -> r`, where `r` is the smallest term of the class. Round 1 had 1,150, from enumeration up to size 5. Round 2 added 33 new ones, using literals 3, 10, " ", "-" and pruning against Lean-proven rules only.
3. Lean at `Ieee.ops` proved 405 of the 1,183 automatically with one fixed tactic script. 778 were dropped, each with a reason.
4. Proven share barely moved (the baseline is re-measured here and equals equiv2's):

   | Set | Before | After |
   |---|---|---|
   | Seed 6 | 115/128 (89.8%) | 116/128 (90.6%) |
   | Old set | 464/530 (87.5%) | 467/530 (88.1%) |
   | Seed 5 | 104/123 (84.6%) | 108/123 (87.8%) |

   No pair that was proven before was lost.
5. Wrong builds: 194 of 194 are still PROVEN-DIFFERENT, 0 false "equal". Mutants: 1,000 run, 0 false "equal". Equal mutants went from 17 to 20 (counted by distinct text); the one new equal mutant was read by hand and is truly equal.
6. 10 of 10 planted false rules were rejected by Lean. 63 of 63 false rules proposed from the weak pool (ordinary whole numbers, short "a" strings) were rejected too. The random sub-term test in both evaluators also rejects all 10 planted rules, which was not required.
7. 10 learned rules fire (8 on the three pair sets, 10 including mutants). They closed 8 UNKNOWN pairs: group A (literal-string characters and slices) 6, group B (numbers equal only by IEEE facts) 1, group C (lists) 1.
8. Pass lines P6, P7 and P8 FAIL. Seed 6 reached 116 (needed 117), the old set 467 (needed 470), and rules firing on the pair sets are 8 (needed 10). The other lines pass, so `check.py` prints SUMMARY FAIL.
9. The bottleneck is the Lean tactic, not the discovery. A diagnostic run with the 617 dropped rules switched on (not valid, since many are false) proved 479 on the old set instead of 467. So some true rules exist that the script cannot prove yet, mostly floor, nested arithmetic and string/list rules.
10. All 163 rules that mention `slen`, `llen` or `sindex` cannot be proven by the script. The kernel unfolds `Ieee.ofNat` on symbolic lengths and times out.

## Tables

| Step | Count |
|---|---|
| Terms generated | 37,830 |
| Already rewritten by the prover's own rules (unstable) | 17,562 |
| Behaviour classes | 11,025 |
| Pairs (term to class representative) before pruning | 6,508 |
| Derivable from prover rules | 10 |
| Already rewritten by an earlier kept rule | 5,257 |
| False on 3,000 fresh strong inputs | 91 |
| Kept as proposals (round 1) | 1,150 |

| Lean outcome (final script) | Count |
|---|---|
| Proposed (unique) | 1,183 |
| PROVEN | 405 |
| Dropped: omega failed (finite-number arithmetic) | 550 |
| Dropped: script cannot state it (length ops) | 163 |
| Dropped: unsolved | 24 |
| Dropped: timeout | 15 |
| Dropped: other / no progress / recursion / heartbeats | 26 |
| Untried | 0 |

| Mutants | Equal | Different | Unknown | False equal |
|---|---|---|---|---|
| Baseline | 19 | 960 | 21 | 0 |
| After | 20 | 960 | 20 | 0 |

## Examples of learned rules
Proven by Lean and used by the prover:
- `mod(a,0) -> NaN`
- `mod(a,neg(a)) -> mod(a,a)`
- `neg(div(0,a)) -> div(-0,a)`
- `slice(s,a,0) -> ""`
- `lt(a,neg(a)) -> lt(a,0)`
- `lt(neg(a),a) -> lt(0,a)`
- `eq(neg(a),a) -> eq(0,a)`
- `sat(cat(s,s),0) -> sat(s,0)`

Proven but unused: 395 rules in the library, such as `neg(mul(Inf,a)) -> div(a,-0)` and `mul(Inf,div(Inf,a)) -> div(Inf,a)`.

Dropped, true but not provable by the script:
- `floor(div(a,-0)) -> div(a,-0)`
- `lt(a,floor(a)) -> false`
- `sat(s,sub(a,a)) -> sat(s,0)`
- `eq(div(a,a),a) -> eq(1,a)`

Dropped, found false by the behaviour test:
- `lt(2,neg(b)) -> lt(b,-1)`
- `lt(2,floor(b)) -> lt(2,b)`
- `add(0,add(a,c)) -> add(a,c)` (fails when `a+c` is -0)

The weak pool proposed 86 rules at size 4. 63 of them are false on strong inputs, and Lean rejected all 63. Examples: `add(0,a) -> a` (-0), `sub(a,a) -> 0` (NaN, Inf), `div(a,a) -> 1`.

## Pass lines

| Line | Result |
|---|---|
| P1 0 PROVEN-EQUAL on 194 wrong builds | PASS |
| P2 0 false equal on 1,000 mutants | PASS |
| P3 learned rules re-proven by Lean, 0 sorry, standard axioms | PASS (10 of 10 re-compiled by `check.py`) |
| P4 10/10 planted rules and the weak-pool rules rejected | PASS |
| P5 no loss against baseline | PASS |
| P6 seed 6 at least 117/128 | FAIL (116) |
| P7 old set at least 470/530 | FAIL (467) |
| P8 at least 30 proven and at least 10 fire on the three pair sets | FAIL (405 proven, 8 fire) |
| P9 accounting has no hole | PASS (1,183 = 405 + 778 + 0) |
| P10 learned rules agree in both evaluators on random sub-terms | PASS (10/10) |
| P11 under 5 minutes, kernel sha unchanged | PASS in isolation (about 2 min 10 s, sha a109d06941d54fd4); overall `check.py` result is SUMMARY FAIL because of P6 to P8 |

## Limits
- **Final rule set.** The final prover contains only the 10 rules that fire. The other 395 proven rules sit in `final/proven_library.json`. Unused rules cannot change results on these sets, and the numbers were identical with all 405 loaded.
- **Re-proof.** Only those 10 are re-proven inside `check.py`. The other 395 were proven earlier by a slightly older script; I did not re-prove them all under the final script.
- **Dropped rules.** Most of the 778 dropped rules were judged only by the first script. Only the 113 rules mentioning `sat`, `slice` or `lget`, plus 25 priority rules, were retried with the improved script (it raises the exponent limit and splits strings). That retry changed 2 verdicts.
- **Round 2.** It gave 0 new proven rules.
- **What "fresh seed 6" means here.** No seed-6 pair was looked at, and no rule was chosen from any pair. A sample of 24 UNKNOWN pairs from the old set and seed 5 was printed once to choose the enumeration vocabulary. The diagnostic run above also used old and seed-5 data to see which unproven rules would help (not seed 6).
- **Trust gap.** The translator from patterns to Lean statements is untrusted. Lean proves the printed statement, not necessarily what the prover reads. The both-evaluator random test is the cross-check.
- **Model.** The IEEE model is the same one equiv2 used. Length rules are all dropped, so the "lengths below 2^53" premise never comes up.
- **Lean memory.** Another helper's Lean once held 10 GB while mine ran. My own process cap was 3.5 GB.

## Files and re-run
Everything is in `C:\Users\ilver\Desktop\AI\work\rules1\`.
- Top level: `PASS_LINES.md`, `check.py`, `check.log`, `final_run.py`, `make_final.py`, `summarize.js`.
- `final/`: `learned_rules.json` (the 10), `proven_library.json` (405), `dropped.json` (778 with reasons), `stats.json`, `used_counts.json`.
- `discover/`: `discover.ts`, `genlean.ts`, `prove.py`, `assemble.py`, `planted.ts`, `test_learned.ts`, `splitweak.ts`, `showr.ts`, `out/` (Lean files and the verdict cache).
- `lean/R1Lib.lean`: the fixed tactic library.
- `toy/equiv1/lib.ts`: the prover copy with learned-rule support (`LEARNED=<json>` env var).
- `results/`: base, after, allrules, summaries.

Re-run: `python check.py` (about 2 min, real Python). Rebuild the rules: `node discover.ts`, `python prove.py`, `python assemble.py`, `python make_final.py`, `python final_run.py`; the full tactic run over all candidates takes about 1 hour of Lean time.
