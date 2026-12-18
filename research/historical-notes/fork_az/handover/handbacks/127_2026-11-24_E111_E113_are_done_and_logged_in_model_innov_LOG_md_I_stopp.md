time: 2026-11-24T19:43:15.410Z
source: agent-ac14b412ac7ee42d3.jsonl
(helper output, saved verbatim; not owner text)

E111-E113 are done and logged in model/innov/LOG.md. I stopped before the full 2 hours, and I did not try any wild vision ideas (113 as you wrote it). The only 113 run was a speed knob.

All runs use the m16c loop with the net_B decoder (DEC_MAX=30) on 12 layer projects (186 roots, every 5th project). The default repeats exactly: built 171, right 166, WRONG 0, twice. My code is in model/innov/e111/ (ts/srv.ts, run.sh, rules_probe.py, summ.py). Nothing outside e111 was edited. I ran one process at a time with OMP_NUM_THREADS=2.

**E112, where the time goes.** On 6 projects (164s wall):
- **Pool build:** the checker `try` call takes 75% of wall. Nearly all of it is building the candidate pool: about 56s in the head `generate`, about 53s in library-call arguments through the old functions, and about 7s on records.
- **Other pieces:** `verify` is 9%, the `finish` own-check and judge are 10%, and the python model plus the decoder together are under 3%.
- **Repeated pools:** 168 of 263 pool builds repeat the same function and inputs (kids of one function).

Two cuts:
- **Cut 1, exact, keep.** I memoised the old-function calls by function and arguments (`ORMEMO=1`). Old-function calls dropped from 11.5M to 0.6M. On 12 projects the result is identical (171 built, 166 right, WRONG 0). Checker CPU went from 299s to 243s (-19%), and wall from 279s to 225s. On a loaded PC wall time varies by 20% or more between identical runs, so I compared CPU.
- **Cut 2, not equal, don't keep.** Caching the whole pool per function and inputs cut wall 22 to 45%, but built fell from 171 to 162 (one project went from 27 to 16 built in a cascade). WRONG stayed 0. A retry with a fresh pool on failure did not help. The pool's cost order depends on the target column, so kids get a different cut.

**E111, rules as guides.** I mined rules on the 186 roots. The default run leaves 15 roots unbuilt (9 open concepts, 6 because a called function was not built). A further 5 roots were assembled but rejected by the loop's own check.
- **Copy rule** (an earlier function gives the same answers): fits 21 roots, 0 of the 15 unbuilt.
- **g(f(x)) = f(x) rule:** fits 25 roots, 2 of the unbuilt. A forced one-hole `call g` cut was accepted for 1 of the 2, and I did not run it to the end.
- **Bool-pass rule** (g(f(x)) always true): fits 0 roots.
- **As accept-checks:** nothing to add, since WRONG is already 0.
- **Verdict:** guides would add at most 1 root of 186. These rule kinds suit real repos, not the toy graphs. This is one 12-project sample and only these 3 rule kinds.

**E113, speed knob.** Narrowing the pool (GEN_P 60 to 30) on top of cut 1 saves 12% CPU, but built falls from 171 to 165. Not worth it.

**Top 3**
1. The loop is a pool-builder: the learned parts cost under 3% of the time, so speed work belongs in the pool generation (`generate`).
2. The memo (cut 1) is free, exact and worth about 19%. A bigger gain needs a pool that does not depend on the target column. Cutting that dependence is where I'd look next, but it will change what gets built.
3. Rules as guides do not help on the toy graphs. The unbuilt roots have no copy, wrap or pass rule, and 6 of the 15 fail only because something they call failed.
