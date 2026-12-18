time: 2026-11-24T16:49:06.286Z
source: agent-aa164dc53ba1e8d54.jsonl
(helper output, saved verbatim; not owner text)

E92 is done. E93 and E94 were not run. I stopped after E92 for time.

**E92 (lazy pools):** the loop uses about 35% less time on long30 and 17% less on layer, with built and right within ±2% and WRONG 0.
- **Setup:** a copy of the m16c loop in `model/innov/e92/`, with the decoder (net_B) on. Defaults are unchanged, so with no env knobs it is the old loop. The new knobs are `LAZY=3` (size-3 pools first), `ESC=n` (size 4 only after n failed tries of that concept) and `CALLN=n` (callee cap).
- **Runs:** each run was alone, one process at a time, with OMP/OPENBLAS/MKL threads set to 2.
- **Noise:** wall time swings about ±20% with PC load. The same baseline ran 432 s and 344 s with identical results, so I also compare pool-generation time.

**long30 (14 graphs, 420 roots):**

| Setup | Wall time | Built | Right | WRONG |
|---|---|---|---|---|
| Current loop (two runs) | 432 s / 344 s | 314 | 299 | 0 |
| Callee cap 60 only | 284 s | 312 | 298 | 0 |
| Lazy, retry size 4 after 1 fail, cap 60 | 404 s | 313 | 299 | 0 |
| Lazy, retry after 3 fails, cap 60 | 332 s | 326 | 313 | 0 |
| Lazy, retry after 3 fails, no cap | 281 s | 319 | 306 | 0 |
| **Lazy, retry after 5 fails, cap 60** | **226 s** | **319** | **307** | **0** |

Pool-generation time was 251 s for the current loop and 133 s for the best setting.

**layer (every 3rd graph, 20 graphs, 412 roots):**
- **Current loop:** 410 s, built 311, right 308, WRONG 0.
- **Lazy (retry after 5 fails) plus cap 60:** 339 s, built 312, right 306, WRONG 0.

Retrying at size 4 after the first fail does almost nothing. A failed try is mostly a wrong operation guess, not a pool-size problem. Escalate per concept only after several fails.

On long30 the faster setting built slightly more, probably because the loop's time budgets are hit less often. That is my reading and I did not test it.

**New LOG lines:** E92 and a combined E93/E94 line (marked NOT RUN) are in `model/innov/LOG.md`. A short message with the E92 numbers went to main.

**Top 3:**
1. Use `LAZY=3 ESC=5 CALLN=60`. It is the safe default for CPU saving. I did not check it on long100 or other ESC values.
2. Pool generation is still about 60% of loop time after E92. PROPOSAL, untested (E93): rank pool candidates by the decoder's probabilities and stop at the first fit.
3. PROPOSAL, untested (E94): escalate to size 4 by decoder confidence instead of a fail count. A cross-project behaviour-fingerprint cache is lower priority. E90 saw only 3% exact duplicate pools inside one project, so the value across projects is unknown.

**Files:** `C:\Users\ilver\Desktop\AI\model\innov\e92\` holds `ts/srv.ts` (the changed checker), `run.sh`, `summ92.py` and `out/*.jsonl` (all runs). Run it with `./run.sh <name> <set> <step> "LAZY=3 ESC=5 CALLN=60"`.
