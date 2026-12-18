time: 2026-11-25T06:55:23.081Z
source: agent-a79c67b891bb27881.jsonl
(helper output, saved verbatim; not owner text)

## Summary (W2 status: still mostly unmeasured)
1. A1 old loop (loop/out/a1_loop.log) is still running, 4 of 12 layers done, WRONG 0 on each. Layer results are 8, 12, 11, 12 right (of 12 each), a running total of 43 right. The old net had 48 on the same four layers, and W1's net had 39. P1 (>= 166 of 186, WRONG 0) is UNMEASURED until all 12 layers finish. To read it: `cd loop; python summ.py a1_loop` once a1_loop.jsonl has 12 lines.
2. The synth job (PID 4224, seed 21, 6000 items) is still running. data/syn_w2a.pkl is not written yet.
3. P2 to P9 and the final old loop are UNMEASURED. They need the final W2-vocab net, which is not trained. The planned steps are remap_all.py, prep_w1.py with W2_VOCAB, training with the old data replayed at least 3 times, then realise2.py, recheck2.py, handcheck.py and the old loop.
4. The code and file list are as in my first W2 report, under C:\Users\ilver\Desktop\AI\w2 (PASS_LINES.md, lib/realise2.py, lib/leafs2.py, ts/w2srv.ts, remap_all.py, runs/a1.pt).
5. I did not kill any process (PIDs 4224, 20024, 5212).
