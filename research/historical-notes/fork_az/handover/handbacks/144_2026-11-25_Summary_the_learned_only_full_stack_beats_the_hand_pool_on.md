time: 2026-11-25T05:21:08.603Z
source: agent-a8e99bed9949cc98e.jsonl
(helper output, saved verbatim; not owner text)

Summary: the learned-only full stack beats the hand pool on every size, and the one WRONG it produced is traced and fixed. All work is in model/innov/e149/ (copy of e139). New LOG lines are E149a to E151 at the end of model/innov/LOG.md. I stopped at about 2 hours of the loop. E151 is a proposal only, not built.

**Table (same project samples, right share, WRONG 0 in every cell after the fix)**

| Set | Roots | Learned-only | Hand pool | M16c |
|---|---|---|---|---|
| layer, 15 projects (STEP 4) | 274 | 246 = 89.8% | 187 = 68.2% | 74.7 |
| long30, 7 projects (STEP 2) | 210 | 196 = 93.3% | 168 = 80.0% | 72.6 |
| long100, 4 projects (STEP 2) | 400 | 349 = 87.2% | 300 = 75.0% | 73.6 |

- The layer learned-only number is the older e139 c15 run, made before the pool fix below.
- The hand-pool layer sample is a different set from the earlier hand-pool runs (E135b), so its 68.2% is not comparable to those.
- Learned-only is 12 to 22 points above the hand pool at every size.
- It does not collapse with size (89.8 / 93.3 / 87.2). Long100 costs about 6 points against long30.

**The WRONG (E149b, E149c)**
- **Where:** long100 project s416, root 18, `lt(f10(x,x), x)` on a string x. The first long100 run had 1 WRONG here (344/400 right); I reproduced it with a dump.
- **Cause:** a decoder leaf, a nonsense fold/sindex/sat/cat chain, fits 106 table rows by chance. It fails on x = NUL + emoji ("\u0000😀").
- **Why it was missed:** the loop's own check (4000 random rows plus edge and aimed questions) never builds a string with emoji, surrogate or accent characters. Its edge strings come from NUL, space and literals only.
- **Fix:** env `ALPHAPOOL=1` in `e149/ts/edgegen2.ts`. The own pool gets every string of length 0..2 over the generator's alphabet plus NUL, \u0001 and ￿, in each string slot (about 500 rows per root). It does not use the judge's sets.
- **Re-run:**
  - s416: 70 right plus 1 WRONG became 75 right, WRONG 0.
  - Same 4 long100 projects: 349/400 right (was 344), WRONG 0.
  - Same 7 long30 projects: 196/210 right, WRONG 0, unchanged.

**Where big projects lose (E149e, E150)**
- **Losses are open concepts:** long30 has 13 of 14 lost roots open and 1 cascade. Long100 has 48 of 51 open, 2 cascade and 1 own-check difference.
- **Cascade is small:** with the hand pool, cascade was 22 of 42 losses on long30.
- **Open concepts per node:** 1.6% on long30, 3.5% on long100. One open concept kills a root.
- **s416 open concepts:** 15 open, one per failing root, at depth 1 to 6, mostly 3 to 4. The tables are numeric leaves with float-rounded values like x/3, values that depend on the character class, and a constant that breaks only at later edge rows.
- **Caller-retry fix not tested:** the retry idea (E150) was not built, because cascade is only 1 to 2 roots per 100.
- **Bigger decoder budget does not help:** HK=1200 on s416 gave 62 right, same as HK=600 (264 s against 173 s). The open concepts are not near misses.

**Top 3**
1. Learned-only stack gives 87 to 93% right on layer, long30 and long100, WRONG 0, 12 to 22 points above the hand pool and above M16c.
2. The WRONG came from the checker pool missing the generator's own alphabet. `ALPHAPOOL=1` fixes it at no loss of right share (+5 on long100). It should become part of the default stack.
3. The size loss is open concepts the decoder cannot solve, not cascade and not decoder budget. The E151 proposal, untested, is column-augmented concept tables, so float quirks such as /3 get an exact helper column from the original function's execution, plus fewer and bigger decoder leaves.

**Caveats**
- Long30 and long100 are samples (7 of 14 and 4 of 7 projects), not full sets.
- Decoder results change with the project order, because the seed is the project's index in the run. s416 alone gave 62 right against 70 in sequence.

**Scripts and files in e149/**
- `fl.sh` (learned-only stack, now with HK/HR/HMAX overridable by env)
- `hp.sh` (hand pool)
- `out/*.jsonl`
- `out/wd.jsonl` (dump of the WRONG)
