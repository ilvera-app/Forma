time: 2026-11-24T20:13:49.965Z
source: agent-ac38177d5a75a9817.jsonl
(helper output, saved verbatim; not owner text)

I ran E114, E115, E116 and the pool-off run you asked for. They are in model/innov/e114/, with LOG lines in model/innov/LOG.md. The test set is the same 12 layer projects (186 roots) with ORMEMO=1, and WRONG was 0 in every run. I stopped after E116 and did not run E117.

**New LOG lines**
- **E114a (hand pool off, your request):** the decoder alone, with cap 200 per project, built 110 and got 109 right. Wall time was about 76 s. The default with the pool is 171 built, 166 right, 189 s. The gap is 61 built and 57 right. Cuts need pool columns, so the pool-off run made none.
- **E114 (learned pool order):** I did not train a scorer, because timing shows it cannot save time. The pool `generate` step takes 88 s of 125 s checker time, and library-call arguments take 21 s. The candidate search a ranking could shorten is only about 5 s.
- **E115 (decoder on hard leaves only):** the checker tries a small pool first, then the decoder, then the size-4 pool only if both fail. The runs below all use per-concept decoder seeds, which makes the default 162 built, not 171:

| Run | Built / right / WRONG | Node CPU | Decoder accepts |
|---|---|---|---|
| default | 162 / 157 / 0 | 213 s | 21 |
| leaf pool size 3, decoder cap 30 | 161 / 156 / 0 | 182 s (-15%) | 29 |
| leaf pool size 2, decoder cap 100 | 159 / 154 / 0 | 170 s (-20%) | 49 |

- **E116 (learned share):** with leaf pool size 1 and decoder cap 200, built is 162, right 157, WRONG 0, the same as the default. The decoder now builds 103 of 243 leaves (42%, up from 9%). Node CPU is 185 s, a 13% saving. The size-4 retry rescued 17 of 25 leaves, and those 25 pay twice. All 239 cuts still come from the hand pool.

**Decoder noise:** the decoder's random stream shifts with call order, so the default moved from 171 to 162 built when I seeded it per concept. Differences under about 9 built are luck, and early E115 results looked like -16 built for that reason. The default itself is deterministic: two runs gave identical numbers.

**Top 3**
1. **E115/E116 (small pool first):** it moves up to 42% of leaves to the learned decoder at no loss in built or right, and cuts 13-20% CPU.
2. **E114/E114a:** the hand pool is the cost (about 70% of checker time) and also the capability gap, since the decoder alone gets 59% of the roots. To move more work to the model, the learned side needs to propose cut children, so that cuts stop needing the pool.
3. **Seed the decoder per concept in all later comparisons.** I did this in e114/dec.py.

**Code:** srv.ts has new env knobs `NOPOOL` and the `ms` leaf pool size on `try`. The changed Python is in e114/diff14.py and e114/dec.py. The scripts are e114/run.sh, e114/run2.sh (adds `DECMAX`) and e114/sm2.py.
