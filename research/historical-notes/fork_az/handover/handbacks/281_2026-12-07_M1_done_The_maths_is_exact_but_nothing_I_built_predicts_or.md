time: 2026-12-07T18:37:43.350Z
source: agent-aa8589478ae0002f0.jsonl
(helper output, saved verbatim; not owner text)

M1 done. The maths is exact, but nothing I built predicts or guides taste better than the simple baselines. Only the cube algebra, the question asker and the spectral-code theorem pass.

**Files** (all in C:\Users\ilver\Desktop\AI\fork_az\guided\m1\): PASS_LINES.md (written first, one amendment before any model ran), MATH.md (definitions, 4 theorems, conjectures labelled), REPORT.md, code (common.py, ma.py, mb.py, mc.py, md.py, md_b.py) and the *_out.txt outputs. All my processes are stopped. Nothing under work/, e2e/, pv4/, night*/ or Ilvera OS was touched.

**Structures built**
1. **Spectral code.** For each degree level, the sorted |Walsh| values (64 numbers). Theorem 1 (proved, 20,000/20,000 checked): equal under variable renaming and input/output negation.
2. **Intent cubes.** A partial truth table with entries 0, 1 or *. Refinement fills rows, composing intents is a meet. Theorem 3: and/or/xor/not on cubes is exact (Kleene lift).
3. **Taste field.** A tropical defect: the sum over nodes of (size minus the exact minimal size of that node's behaviour), used to guide rewriting with the 44 textbook laws.

**Results against the pass lines**

| Line | Needed | Got | Result |
|---|---|---|---|
| MA: spectral code predicts size 9 vs 10 (train sizes ≤ 8, test 9 vs 10) | AUC ≥ 0.70 and ≥ best baseline + 0.03 | spectral code 0.508 (spectral + ANF 0.564); baselines: linear 0.654, J-C 40 features 0.623 | FAIL (early kill) |
| MA: spectral code, held-out spectral groups | AUC ≥ 0.70 | spectral code 0.646; spectral + ANF 0.794, but J-C's 40 features give 0.831 | FAIL |
| MB1: code equal on renamed/negated copies | 100% | 20,000/20,000 | PASS |
| MB2: near-twins (≤ 2 rows apart) have near codes | ≤ 0.5 × random | 0.80 | FAIL |
| MB3: nearest code neighbour has similar size | ≤ 0.7 × random | 0.93 (shuffled control 0.88) | FAIL |
| MC1/MC2: cube algebra exact; refinement monotone; N = N0 + N1 | 0 errors | 0 errors (22,964 lift, 60,000 meet-law, 20,000 refinement checks) | PASS |
| MC3: max-gain question asker | ≤ 0.8 × best simple | 18.7 questions vs 32.2 (random rows) and 45.3 (fixed order) | PASS |
| MC4: taste prior 2^-size helps questions | ≤ 0.9 × uniform | 0.99 | FAIL |
| MD1: taste-field search reaches exact minimum | ≥ plain + 5 points | taste 66.5% vs plain size 93.5% (200 tasks, 300 states) | FAIL, 27 points worse |

- **MC3 caveat:** 18.7 questions is essentially the information limit (log2 331,590 = 18.3), so it is a good 20-questions asker, not evidence of taste.
- **MD1 extra check (not a pass line):** at budgets of 20, 60 and 120 states, plain size wins every time (82/87/96% vs 66/69/70%). This is even though the taste energy uses the exact table of minimal sizes as an oracle.

**Findings**
- All 331,590 functions fall into only 119 spectral types. 89 of those first appear at size 9, so training on sizes ≤ 8 sees about 28 types and 88% of the test functions are in unseen types.
- Even a perfect per-type mean fitted on all the data reaches only AUC 0.694. So any model that sees only the spectral code cannot pass 0.70 in this world. J-C's 0.62–0.65 stands.
- Functions one row apart barely exist: 0 of 200,000 tries. Pairs up to two rows apart were used instead.
- Near-twins are no nearer in spectrum than random pairs.

**Caveats**
- The orbit-aware split was amended before any model ran: dropping every training function whose spectral type appears in the test would have removed almost all training data. I ran no-drop plus a held-out-group split instead.
- Tasks in MD start from random inflations of minimal programs (mean size 17.3 vs minimum 7.5); a harder start was not tested.
- Nothing here is learned; all structures are fixed formulas.
- Sheaf gluing, hyperdimensional binding and the category view are only sketched in MATH.md, not built or tested.

**3 best next ideas**
1. Use cubes plus the max-gain asker as the arena's intent type. It is exact and proved. Test it on the real function pool, with probe inputs instead of the 64 rows.
2. Make the defect energy use a learned size estimate instead of the exact table, or use it only to prune. First a size predictor that works has to exist; none does yet.
3. Use the spectral type as a cheap retrieval or bucket key for behaviour fingerprints on the coverage problem, not as a taste signal.

**Drop condition:** drop "encode taste in spectrum or defect". The taste field loses even with an oracle, and the spectral code is capped below 0.70. Keep only the cube algebra.
