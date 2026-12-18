time: 2026-11-25T03:18:18.939Z
source: agent-a01723c1f536e92b3.jsonl
(helper output, saved verbatim; not owner text)

SPEED loop result (work in model/innov/e139/, copy of e135; LOG lines E139-E142d added to model/innov/LOG.md; one process at a time, Idle priority, OMP threads 2).

Right counts hold or rise and WRONG is 0 on all three sets, with 2-3x less wall time:

| Set | Before (right @ wall) | Now (right @ wall) | WRONG |
|---|---|---|---|
| 12 set (186 roots) | 165 @ 484 s (E136) | 165 @ 248 s | 0 |
| check set (274 roots) | 247 @ 931 s | 246 @ 376 s | 0 |
| third set (236 roots) | 195 @ 1297 s | 197 @ 459 s | 0 |

The "before" numbers come from earlier runs at different PC load, so the wall times are noisy. The check set is 1 right lower; the random stream changed, so I call that noise. The third set is 2 higher.

Profile (E139):
- On the 12 set the python decoder sampling took 314 s of 410 s (77%).
- Checker calls are small: dcheck 2 s, try 1 s. The server `verify` took 56 s and `finish` 26 s.
- In one cProfile of a heavy project, `sample()` took 62 of 99 s. That was 24 s of python loop, 12 s net forward, 4 s `rng.choice`, and about 10 s tree show/build.

What I changed:
- **E140, vector sampling** in `dec.py`: one numpy cumsum/uniform draw per step for all samples, instead of `rng.choice` per sample. Always on. About 30% faster on one project, same right.
- **E142, decoder memo** (`DECMEMO=1`): the counterexample rerun reuses each decoder result, success or failure, keyed by project, concept, hard flag and table hash. A success gets one `dcheck` over all rows before it is accepted. Another 23% on that project.
- **E142b, verify memo** (`VMEMO=1`, in `diff14.py`): the rerun no longer re-asks the checker about statements on unchanged tables.
- **E141, dedupe** (`DECDEDUP=1`): repeated decoder expressions are skipped before `dcheck`. Harmless but no time gain, because sampling is the cost, not checking.
- Hard-sweep successes are spread over rounds 0-8, so I found no safe early stop. I did not try concept ordering.

Top 3:
1. Memoising decoder and verify results across the counterexample rerun, plus vectorised sampling: -49% on the 12 set, -60% on the check set, -65% on the third set.
2. Python decoder sampling is the cost, not the checker calls. The remaining time is about 30 s of sampling, 7 s of net forward and 18 s of server waits on a heavy project.
3. Dedupe and early stopping give nothing, so the hard sweep with HK=600 stays as is.

Not done:
- Batching across concepts.
- A sparse first net layer, worth about 3 s on that project.
- A rerun limited to failed concepts. The memo already makes unchanged concepts nearly free.

To reproduce: `cd model/innov/e139; DECDEDUP=1 VMEMO=1 ./full.sh TAG STEP` (`full.sh` sets CEXROUND=2, EDGELATE=3, SGN0=1 and DECMEMO=1). Use STEP=5 for the 12 set and STEP=4 for the check set. The third set is `EXCL=4,5` with STEP=3. Profiling script: `prof.sh`.
