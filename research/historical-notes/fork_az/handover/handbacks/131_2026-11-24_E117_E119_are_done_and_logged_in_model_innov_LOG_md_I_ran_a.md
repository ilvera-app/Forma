time: 2026-11-24T20:51:19.691Z
source: agent-a6c02e592cc0de178.jsonl
(helper output, saved verbatim; not owner text)

E117-E119 are done and logged in model/innov/LOG.md. I ran about 1 hour of the 2 planned because every run is one process and each takes 1-4 minutes. WRONG stayed 0 in every run. All work is in model/innov/e117/ (copy of e114). The setup is 12 layer projects, 186 roots, LEAFS=1 DECMAX=200 ORMEMO=1. The E116 baseline reproduced at built 162, right 157, WRONG 0, 202 s.

New LOG lines (E117, E118, E119):
- **E117, learned cuts: negative.** The loop still proposes (nk, op) from the learned heads. The checker now first builds child tables by inverting the op on the parent table, with the hand pool as fallback. It composes the children on all rows and rejects any child equal to the parent or an ancestor.
  - All 9 inversion ops: 153 built / 147 right, 250 s, 34% of cuts learned (123 of 366).
  - Only list/rec/not/neg: 159 built / 154 right, 225 s, 7% of cuts learned (33 of 458). Inversion adds chains, so total cuts roughly doubled (239 to 458).
  - The pool's real cuts are mostly `call f` (50 of 147 logged cuts) and `if` (29), and those cannot be inverted.
- **E118, no pool at all, with inversion cuts: positive.** Built 126, right 122, WRONG 0, 128 s. The E114a decoder-only run was 110 built / 109 right. The gap to the pool run's 157 right shrinks from 48 to 35 roots. The gain comes from 130 inversion cuts, a hand-written checker step. Only the (nk, op) choice and the leaf decoder are learned.
- **E119, pool rescues logged as training data: log works, fine-tune negative.** The log (out/cl119.jsonl) holds 147 pool leaves, 239 pool cuts with 313 child (table, expression) pairs, and 103 decoder leaves. About half the pool leaves use `call`, which the decoder vocabulary lacks. I fine-tuned the decoder on the 97 usable distinct pairs from the 6 even projects and scored it no-pool on the 6 odd held-out projects (88 roots).

| Decoder | Settings | Right of 88 |
|---|---|---|
| Base net_B | none | 60 |
| Fine-tuned | rep 8, lr 2e-4 | 52 |
| Fine-tuned | rep 30, lr 3e-4 | 49 |
| Fine-tuned | gentle (rep 4, lr 5e-5, replay 2000) | 59 |

The format works, but 97 pairs are too few.

Top 3:
1. The learned side alone now gets right 122 of 186 (was 109). The remaining gap is cuts through `call` and `if`, which need the hand pool's columns.
2. Next lever is `call` in the decoder vocabulary. Half of the pool rescues use it and the decoder cannot write it. After that, a learned or oracle-guided way to build the child tables of `call` and `if` cuts.
3. For the G1 GPU run, use the CUTLOG format. Log all 60 layer projects plus the other sets to get thousands of pairs, and keep a replay mix, because fine-tuning on 97 pairs hurt.

Files are in C:\Users\ilver\Desktop\AI\model\innov\e117\: ts\srv.ts (tryCutInv, CUTLOG, CUTINV, INVOPS knobs), e119_ft.py, run2.sh (SHARD, NSH, DECNET), out\cl119.jsonl.
