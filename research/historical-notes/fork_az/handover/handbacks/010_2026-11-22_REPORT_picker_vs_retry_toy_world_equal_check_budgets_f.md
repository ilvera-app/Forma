time: 2026-11-22T23:38:14.697Z
source: agent-abf8c90a906eb40c8.jsonl
(helper output, saved verbatim; not owner text)

REPORT: picker_vs_retry (toy world, equal check budgets) — files in C:\Users\ilver\Desktop\AI\toyworld\picker_vs_retry\

SUMMARY (10 lines)
1. The learned picker is clearly needed in this toy. At 30 checks: P1 99.7% solved vs best cheap picker 1.8%. At 1000 checks: P1 100% vs 61% (P2 + iterative deepening) and 55% (P3 + iterative deepening).
2. Wrong programs: 0 of 5,176 returned programs (python ev, plus both core.ts evaluators in verify.ts).
3. Pass lines (written before the run): H1 (budget 10) FAILED, H2 (budget 30) PASSED. So the hypothesis as stated FAILS on H1. The reason is a floor effect, not a close race. A 10-15 part wish needs at least 10 checks (P1 min 10, median 15), so P1 only reaches 7.5% at budget 10. Everyone else reaches about 0%. The gap is 7.4 points, not 20.
4. The 20-point lead holds from 30 checks up. It is 98 points at 30 and 38 points at 1000.
5. REGISM warning check: run-and-retry alone is not enough here. Random and simple-score pickers get 61% and 55% at 1000 checks, and only if the search goes shallow-first.
6. Learned ordering inside the same retry search (P1b) equals P1 (99.8%). So the gain comes from the learned ORDER, not from the level-by-level k=1 style. Retry on top of it adds almost nothing (P4 99.8% without any retry; P1 100% with widening).
7. Nothing was found where P2/P3 beat P1 (0 wishes at any budget).
8. Retry does help the learned picker a little: P1 solves the 2 wishes that pure k=1 (P4) and P1b miss, at 122 and 197 checks. P1 widening is worth +0.2 points.
9. Wall time: whole run about 20 minutes on CPU, no GPU.
10. TESTED = everything below. PROPOSAL = the notes on what the result does not show.

TABLE (1200 test wishes, 10-15 parts, solved % within budget; same exact check, same data)
picker | 10 | 30 | 100 | 300 | 1000 | mean checks (solved) | median | wall s
P1 learned raw-A, k=1 then widen | 7.5 | 99.7 | 99.8 | 100.0 | 100.0 | 16.0 | 15 | 136
P1b learned order + DFS backtracking | 7.5 | 99.7 | 99.8 | 99.8 | 99.8 | 15.7 | 15 | 97
P2 random + feedback (DFS, depth 10) | 0.1 | 1.8 | 2.0 | 2.9 | 6.1 | 363 | 307 | 276
P2id random + iterative deepening | 0.0 | 0.2 | 0.9 | 13.2 | 61.2 | 531 | 510 | 159
P3 fewest-distinct-values + DFS | 0.0 | 0.5 | 2.2 | 4.8 | 8.9 | 409 | 261 | 348
P3id same + iterative deepening | 0.0 | 0.0 | 0.9 | 6.5 | 55.5 | 534 | 516 | 217
P4 learned, pure k=1, no retry | 7.5 | 99.7 | 99.8 | 99.8 | 99.8 | 15.8 | 15 | ~0
Best of P2 variants: 0.1 / 1.8 / 2.0 / 13.2 / 61.2. Best of P3 variants: 0.0 / 0.5 / 2.2 / 6.5 / 55.5.
Wrong programs: 0 for every row. Returned / "can't" counts: P1 1200/0; P1b 1198/2; P2 73/1127; P2id 734/466; P3 107/1093; P3id 666/534; P4 1198/2.

PER DEPTH (d* = shallowest possible depth), budget 30, solved %:
d* 2 (n=11) / 3 (226) / 4 (579) / 5 (254) / 6 (129) / 7 (1):
- P1: 100 / 100 / 99.8 / 99.6 / 98.4 / 100
- P2: 0 / 1.3 / 2.4 / 1.2 / 0.8 / 0
- P2id: 18 / 0 / 0 / 0 / 0 / 0
- P3: 0 / 0 / 0.5 / 0.8 / 0.8 / 0
- P3id: 0 at every depth
Budget 300:
- P1: 100% at every depth.
- P2id: 100 / 65 / 0 / 0 / 0 / 0.
- P3id: 100 / 30 / 0 / 0 / 0 / 0.
- P3 (DFS): 0 / 0 / 3.1 / 10.2 / 10.9 / 0.
Cheap pickers only solve the shallow wishes (d* 2-3) within budget. At d* 4 and deeper they get almost nothing under 1000. By size at 30 checks, P1 is 99.0-100% at every size; the cheap pickers are 0-3.5%.

PASS LINES (PASS_LINES.md, written before the run, unchanged)
- H1 (budget 10, P1 minus max(P2,P3) at least 20 points): FAIL (7.5 vs 0.1 = 7.4).
- H2 (budget 30, at least 20 points): PASS (99.7 vs 1.8 = 97.9).
- Hypothesis "both must hold": FAIL as written. Honest reading: P1 is far ahead from 30 checks up, and nothing can solve in 10.
- W0 wrong = 0: PASS.
- W1 (info): at 300 and 1000, P2/P3 are NOT within 5 points of P1 (best 13.2% and 61.2% vs 100%).
- W2 (info): P4 vs P1 differ by 0.2 points at 300 and 1000, and are the same up to 100 checks.

EXAMPLES (looked at before believing the numbers)
1. Wish #13, 10 parts, d*=4. Rows 1 and 2 are y, row 0 is y with first cell 7. P1 found `if y then y else (if x then y else (3+(3+1)))` in 11 checks. P2id found the same program in 526 checks. The programs are identical; only the search cost differs.
2. Wish #195, 10 parts. P1 needed 122 checks and built `if x then (3+(3+(3+2))) else y`. P1b and P4 failed it (wrong first pick). P2id solved it in 595 checks.
3. Wish #835, 14 parts. P1 needed 197 checks. Nobody else solved it.
4. Never did P2 or P3 solve a wish within budget that P1 did not (0 wishes at 30 and at 1000). P1 beats P2id on 466 wishes and P3id on 534 wishes at 1000.

TESTED vs PROPOSAL
- TESTED: all numbers above. This covers the 1200 test wishes, 7 legal splits per wish, a leaves-only library, and the splitter_v2 raw-A model (not retrained). Budget = leaf checks + split checks, counted the same for all pickers.
- Implementation choices:
  - Cache is free: a wish seen again costs nothing.
  - Depth limit is 10 for all search pickers.
  - P2 uses a fixed random seed per wish (1000 + wish index).
  - P3 breaks ties by candidate index.
  - P1 widening is k=1,2,3,... restarts with checks summed. A pass that goes over 1000 counts as unsolved.
  - P4 is P1's first pass; its "no budget" solved count is 1198/1200 with mean 15.8 checks.
- PROPOSAL (not tested): in a bigger world with many more legal splits, the learned picker's lead should likely grow. But the cheap picker could also be much stronger with a better non-learned score, e.g. a safety check "can this child still be built". I did not test either.

LIMITS
- Only 7 legal splits per node. The cheap pickers' difficulty here comes from depth (4-6 levels), not from branching. That is small for a real world, but it is the same setting as splitter_v2.
- P3 is one simple score. A smarter hand score might do better. P2 and P3 get the best of their two search styles per budget, which favours them.
- Budget 10 is below the minimum (10-15 parts need at least 10 checks), so H1 was close to impossible for any picker. I should have set the budgets or the hypothesis around that. I did not change it, per your rule.
- The learned model was trained on the same distribution as the test (same generator as splitter_v2), so this shows it is useful in-distribution, not on new kinds of wishes.
- The checks count includes the leaf check at each node. A different counting rule would shift the numbers a little but not the picture.
- Results cover one random seed for P2.

FILES (all in C:\Users\ilver\Desktop\AI\toyworld\picker_vs_retry\)
- PASS_LINES.md: written before the run.
- pvr.py: runs all pickers. It imports splitter_v2/splitter2.py and the splitter_v2/data_k2 model, which were not edited.
- verify.ts: checks every program with both core.ts evaluators.
- analyze.py: builds the tables.
- results.json, log_run.txt, log_verify.txt, log_analyze.txt.

RE-RUN
Run from the picker_vs_retry folder.
1. `%LOCALAPPDATA%\Programs\Python\Python312\python.exe pvr.py` takes about 20 minutes.
2. `node verify.ts`
3. `python -I analyze.py`
It needs splitter_v2/data_k2 (lib.json, tests.json, model_raw_A.npz) to exist. No installs.
