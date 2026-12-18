# LEAN1 REPORT: can a tiered judge (exact check, SAT, Lean) be fast enough? (2026-12-07)
Plain words. Pass lines were written first: PASS_LINES.md (not moved). All code and data are in fork_az/guided/lean1/. worldmodel/ and the kernel were not touched. No download was needed: Mathlib was already on disk (knowledge/mathlib, same Lean 4.36, prebuilt). Lean ran at Idle priority, 1 process (2 at a time at most), peak RAM 0.8 GB without Mathlib, 3.5 GB with Mathlib. Disk C stays at 104 GB free. No processes of mine are left running.

## Verdict in one line
YES on speed: Lean proves our small boolean laws at 10,000-40,000 per hour on one process, no false law is ever accepted, and a plain exact check is 2,000 times faster still. NO on "smart" parts: a tactic picker does not beat a good fixed order (the task is too easy), and a Lean-proven rule store is NOT better than the same number of random true rules for shrinking. The 20 "how it works" lists are correct (0 wrong), but they are only boolean-toy laws.

## Table
| Test | Pass line | Got | Result |
|---|---|---|---|
| P1.1 Lean-checked lemmas per hour, 1 process | >= 1,000 | 10,200 to 39,600 per hour in batches (decide 25,000; bv_decide 14,000; the 1,081-law store: 39,600). One lemma per fresh process: 4 s (900/hour). | PASS (only in batches) |
| P1.2 true lemmas proven by some tactic | >= 95% | 441 of 441 = 100% (decide proves all 238 over Bool; bv_decide proves all 203 over 64-bit BitVec) | PASS |
| P1.3 false statements accepted | exactly 0 | 0 of 78 false statements, under every tactic (10 std + 14 Mathlib runs) | PASS |
| P1.4 memory | <= 4 GB | 0.5-0.8 GB (3.5 GB with Mathlib) | PASS |
| Tier 0 + Tier 1 >= 100,000 laws/hour | | Tier 0 exact: 55 microseconds per law = 65 million per hour. Tier 1 SAT (cadical, one process per law): 110 ms = 33,000 per hour. | Tier 0 PASS; Tier 1 alone NOT (in-process SAT not measured) |
| Q2 picker vs best fixed order | >= +20 points first-try | picker 99.7% (one run 100), best fixed order 100%, shuffled control 97.5%. Only the "declared order" (decide first) is bad: 54%. | FAIL (ceiling: decide/simp/native_decide prove every Bool law) |
| Q3 proven store: T+P vs textbook T | >= +3 and >= +3 over random | T+P 96.4% vs T 92.2% = +4.2 (+-0.6). But T+random 1000 true rules = 98.1% (all-rules pool) / 97.4% (small pool). T+P minus T+random = -1.7 (+-0.5) | FAIL (second half) |
| Q4 plain-words lists, 20 functions | 0 wrong, informative | 107 laws, 19 twin differences: 0 wrong (each re-evaluated by separate code on all 64 rows; Lean verdict = exact truth on all 211 statements). 5.4 laws per function, 19 of 20 with a twin. | PASS (toy world) |

## Q1 in detail (Lean speed)
Statements: L1 = 88 laws the arena found alone (Dbasis), L2 = 100 more from D1000 (spread over sizes), L3 = 50 "what a made function does" lemmas (20 functions of size 5-8: symmetric in 2 inputs, does not depend on a variable, only-up / only-down in a variable, all-equal-inputs rule, flipping all inputs flips the answer), N = 42 FALSE statements (30 mutated laws + 12 false function claims), checked false by the exact check first. Two forms: Bool (3 vars) and BitVec 64 (one law for ALL functions of 6 variables at once). Lean timing comes from markers between theorems (so it also counts marker cost: numbers are a bit low).
Per tactic, true lemmas proven (Bool form / BitVec form):
| tactic | Bool 238 | BitVec 203 | note |
|---|---|---|---|
| decide | 238 | 0 | BitVec: gives up, 7 s each when uncapped (I capped at 3,000 heartbeats) |
| native_decide | 238 | not run | on BitVec 64 it would loop 2^64: not run |
| simp | 238 | 26 | |
| cases-split + decide | 236 | n/a | misses 2 |
| bv_decide | 207 | 203 | fails on 31 "if ... then ..." function claims over Bool (only-up/only-down); proves every BitVec law |
| omega | 0 | 0 | no numbers in these laws: useless |
Time: Bool decide 42 ms mean, bv_decide 175-230 ms. One fresh Lean process costs 4 s (6.5 s with BVDecide import): batch many lemmas per file. Batch wall time includes this and the markers.
Honest limits: these laws are tiny (<= 6 variables, <= 16 nodes), that is why everything is fast. The 1,081-law store was all proven by decide in 98 s.

### Mathlib extra (separate; same pass lines, not moved)
Tactics added: norm_num, aesop, simp_all, tauto, ring (not useful: no ring laws), plus decide/simp/omega/bv_decide re-run with import Mathlib.
- Bool form: nothing new. decide/simp/norm_num/simp_all all prove 238 of 238; aesop 108, tauto 48 (worse).
- BitVec form: simp 26 -> 30, norm_num 29, aesop 53, simp_all 30. Still only bv_decide proves all 203, and bv_decide is in plain Lean (no Mathlib).
- Cost: first Mathlib start 13 minutes cold (disk), then about 60 s for one lemma in a fresh process (vs 4 s), 3.5 GB RAM (vs 0.5), 90-125 s per 240-280 lemma batch (vs 25-60 s). Zero false accepted.
- So for these laws Mathlib adds nothing that matters. It would matter for number/order laws (not here).

## Q2 tactic picker
Picker = best tactic per lemma shape (form, kind, number of variables, has xor), learned on a random half, tested on the other half, 20 splits. First-try success: declared order 54.0 (+-1.8), best fixed order 100.0, picker 99.7 (+-1.1), shuffled labels 97.5 (+-3.1). Cost to first success: declared 0.51 s per lemma, fixed/picker 0.10 s. So the picker beats the declared order by 46 points and 5x in time, but the pass line was the BEST fixed order: +0 points. FAIL. Why: decide/simp/native_decide never fail on Bool, bv_decide never fails on BitVec, so one good order is already perfect. A picker could only matter where tactics really differ (harder lemmas); not shown here.

## Q3 proven store and shrinking (t4 test: 5,000 random programs, true minimal size known, 60 states, slack +1, paired)
| arm | reaches true minimum |
|---|---|
| none | 2.8% |
| T textbook | 92.2% |
| P alone (1,081 Lean-proven rules) | 91.8% (-0.4 +-0.8 vs T) |
| T + P | 96.4% (+4.2 +-0.6 vs T) |
| T + 1,000 random true rules (3 draws, all-rules pool) | 98.1 / 98.1 / 98.0 |
| T + 1,000 random true rules (3 draws, size<=12 pool) | 97.4 / 97.4 / 97.3 |
| T + 88 discovered rules (Dbasis, Lean-proven) | 96.3 (+4.1 vs T; +3.1 +-0.5 vs T + 88 random from all rules; +2.5 vs 88 random from size<=12 pool) |
Reading: more true rules help a lot (T alone 92 -> 98 with 1,000 random ones). The Lean-proven store gains over T, but a random set of the same size gains MORE (by 1.7 points). Lean proof adds safety (every rule is proven), not speed or better rules. Only at 88 rules the discovered set beats random-from-all-rules by +3.1 (not by the other random pool). The store I used is "D1000 + Dbasis" as the arena left it; I do not know how D1000 was ordered. All rules were true anyway, so Lean accepted all of them: no rule was filtered.

## Q4 "how it works" product (q4/q4_list.txt)
20 functions (size 5-8, from the exact table). Each has Lean-proven laws in words (all 211 candidate statements were run through Lean; Lean agreed with the exact truth table every time) and the nearest twin: another function of equal or smaller size that differs from it on the fewest rows where the difference is a simple program, said as "differs exactly when (a & (d & f))". Example, function 11: x2 ^ (x0&x3&x4): swapping a,d,e changes nothing; does not depend on b or f; nearest twin is just "c" (size 1), differing exactly when a&d&e (8 of 64 rows). Check: separate evaluator on all 64 rows: 0 wrong of 107 laws, 0 wrong of 19 twin differences; I also followed functions 0, 11 and 18 by hand: true. Redundant lines (a variable that is not used also "swaps" and is "only-up") were removed. Weak spot: "all inputs equal -> same answer" is nearly always true for monotone functions, so it says little. I did not test whether a human finds these lists useful (the pd report already showed twin differences do not predict taste).

## What Lean cannot do here (plain)
- Real JS functions need a JS meaning written in Lean. Not built. These proofs are about the boolean toy world only (4 operations on 6 variables).
- Proof-soil showed solver goals do not repeat across libraries; so a store of proven laws helps only inside the same small world.
- Lean proves "these are equal", it does not choose which law is useful. The arena still needs the exact check and mining to find laws; Lean is a safety gate behind them.
- Tests I did not run: native_decide on BitVec 64; any hard lemma (bigger worlds, 8+ variables), where bv_decide may take much longer; an in-process SAT call.

## Where the tiers fit (answer to the owner's question)
Tier 0 (exact check, microseconds) must run on everything. Lean is fast enough as a second gate: a law that passed Tier 0 gets a Lean proof in about 0.1 s inside a batch (about 1 s with startup if one at a time). So "arena runs really fast and then proves" works for this world, because Tier 0 is already exact there. Lean adds a proof object (understanding, trust), not extra coverage. Tier 1 (SAT) was not needed here: exhaustive check beats it at 6 variables.

## 3 best next ideas (proposals, untested)
1. Go where exhaustive check breaks: 20+ variable or 32-bit number laws. There Tier 0 is gone, SAT (bv_decide) is the gate; measure Lean vs plain SAT time and what fails.
2. Use Lean proofs as the reason for a rule: a proved rule can be used in the shrinker with proof kept, and the arena can ask "why is Q a twin of P" and get a proof of the exact difference. Test with a harder lemma family where tactics differ (so a picker can matter).
3. Rule choice for shrinking: random true rules already give +6; try picking rules by "how often they fire" instead of by Lean/proof (a cheap test on this same 5,000-program set).

## What would make me drop this line
If at 20+ variables or on real code Lean/bv_decide takes minutes per law or fails often, Lean stays a rare final check, not part of a fast loop.

## Files
PASS_LINES.md, REPORT.md; lib.py, gen_lemmas.py (lemmas.json), build.py, run_all.py (matrix_std.json, matrix_math.json), analyze.py, summ.py, tiers.py (tiers.json), prove_store.py (proven_store.txt, store.json), q3/ (arms.py, stats.py, rule sets, outputs), q4.py (q4/q4_list.txt, q4/recheck.json), logs run_*.log, generated Lean files in work/.
