time: 2026-11-25T07:22:51.168Z
source: agent-a79c67b891bb27881.jsonl
(helper output, saved verbatim; not owner text)

## Summary (W2: no new measurements since my last report)
1. The w2a training (train_w2.sh, 9000 steps, runs/w2a.pt, log runs/w2a.out) is still running. The A1 old loop (loop/out/a1_loop.*) had 6 of 12 layers done at my last look: 62 right of 72, WRONG 0. Its 12-layer total is not in yet, so P1 for A1 is UNMEASURED. A monitor (task btn7l1rgp) fires when a1_loop.jsonl reaches 12 lines.
2. P1 to P9 for the final net are UNMEASURED.
3. Still to do after w2a finishes:
   - Old loop with DECNET=runs/w2a.pt and W2_VOCAB=vocab_w2.json.
   - `lib/realise2.py runs/w2a.pt out/final_held_N.jsonl held N 2` for two shards.
   - `lib/recheck2.py` and `lib/handcheck.py`.
4. Nothing was killed. Files and code are as in my earlier reports, under C:\Users\ilver\Desktop\AI\w2 (PASS_LINES.md unchanged).
