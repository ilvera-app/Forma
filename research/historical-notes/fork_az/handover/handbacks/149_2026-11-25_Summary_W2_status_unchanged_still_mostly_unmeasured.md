time: 2026-11-25T06:53:58.333Z
source: agent-a79c67b891bb27881.jsonl
(helper output, saved verbatim; not owner text)

## Summary (W2 status: unchanged, still mostly unmeasured)
Only one new data point since my last report. Everything else is unmeasured.
1. A1 old loop (loop/out/a1_loop.*): running. Layer 1 of 12 gave 8 right of 12 roots, WRONG 0. The old net got 12 on that layer and W1's net got 5. One layer says little. P1 (>= 166, WRONG 0) is UNMEASURED until all 12 layers finish. To read it, run `cd loop; python summ.py a1_loop` once a1_loop.jsonl has 12 lines.
2. Synth (PID 4224, seed 21, 6000 items): still running. data/syn_w2a.pkl is not written yet. A monitor is armed to fire when either the loop finishes or that file appears.
3. P2 to P9 and the final old loop: UNMEASURED. They need the final W2-vocab net, which has not been trained. The planned steps are remap_all.py, prep_w1.py with W2_VOCAB, training with the old data replayed at least 3 times, then realise2.py, recheck2.py, handcheck.py and the old loop.
4. The code and file list are as in my first W2 report, under C:\Users\ilver\Desktop\AI\w2 (PASS_LINES.md, lib/realise2.py, lib/leafs2.py, ts/w2srv.ts, remap_all.py, runs/a1.pt).
5. I did not kill any process (PIDs 4224, 20024, 5212).
