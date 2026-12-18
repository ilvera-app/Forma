time: 2026-11-27T18:06:33.035Z
source: agent-a91c24a5b0ea55138.jsonl
(helper output, saved verbatim; not owner text)

STOPPED EARLY on the coordinator's request, to answer the process message. PV3 is NOT finished and there is no REPORT yet.

**Processes**
- I killed only PID 48328 (ngeohash__encode_int.exe from t3/ty1/out/rust, started 18:20). Its parent, PID 44380, was one of my own shard runs, which I had killed. That orphaned the exe.
- I did not touch the other four. They are not mine:
  - 43932: C:\Users\ilver\Desktop\AI\ty1\out\rust\ngeohash__encode_int.exe, started 15:02.
  - 41668 and 53548: t2\ty1\out\rust\ngeohash__encode_int.exe, started 15:27 and 16:37.
  - 13068: p2\data\rustbin2\one_ngeohash_encode_int.exe, started 15:35.
- All four started before pv3 existed or live in other folders (ty1, t2, p2). Kill them if they are not wanted.
- My test runner already limits each exe to 20 s, then 3 s per input (timeout in pv3/rust_p2.py, lines 89 and 96). An orphan can only appear when I kill my own parent process. I will not do that again.
- I have no pv3 processes running now.

**State of the work (all in C:\Users\ilver\Desktop\AI\pv3\)**
- Two background pv3 runs were still going when I was interrupted (decode_bbox_int and diff_commonPrefix). Their results were not read. They are under pv3/data/p2out/.
- The kernel was not touched.
- Fixed in the engine:
  - The 3 index lemmas (clamp_idx, rel_idx, code_at) are now proven by z3 in about 1 s each (data/lemmas3.json). The Rust side uses the same term as the spec. This removed the old timeouts.
  - Identical terms on both sides are now equal without asking the solver.
  - A real bug in the PV2 spec: `str[x]` for |x| >= 2^53 read element 0, where JS gives undefined.
- Added support for:
  - Date, records, and Vec results; Vec parameters (BOUNDED, length <= 3).
  - Closures without captures, `reduce`, `Object.keys`, object destructuring.
  - Option parameters, now split into cases.
  - Constant-size table loops, unrolled exactly.
  - Callee summaries for compositional proofs (data/summaries.json, run with SUMM=1).
  - Run `python big.py orig 4` to get a large stack; this fixed a deep-recursion crash on the moon functions.
- PROVEN now, from the partial runs (spot checks only, not a clean full pass):
  - Moved from UNKNOWN or unsupported to PROVEN: trimEnd (unbounded loop), forceType (Vec return), assertValidOperator (throws), fourHexEscape, wrapPi, deltaT, toDaysTT, fromJulian and toDays (Date), xyzToLab (record), sunCoords, nutationObliquity, moonCoords, getPosition, solarTransit, getMoonPosition, getMoonIllumination, moonHeight, moonHourAngle. Of these, getPosition, getMoonPosition and getMoonIllumination are public.
  - isTokenValid (public): PROVEN with an unbounded loop invariant plus the isTokenCode summary.
- Still UNKNOWN or open, as last seen:
  - diff_commonPrefix: the loop invariant ran out of time (the loop-proof step exceeded 180 s).
  - parsePos: not in lockstep. Rust exits on NaN at once, JS keeps looping. Both end with NaN, but this engine cannot prove it.
  - trimTabAndSpaces: needs split/map/join over an unbounded list.
  - isTypeValid, parameterValue, unescapeQuotedPairs, commonSuffix, commonOverlap_, and refineMoonCross (time limit).
  - validateInput: UNKNOWN with no reason recorded.
  - encode_int, decode_bbox_int, decode_int, neighbor_int, bboxes_int: not yet re-run with summaries.
- Written: PASS_LINES.md. It lists the assumptions, including the js_round floating-point form checked in node (2,000,024 inputs, 0 mismatches). It was written before the final runs.
- Not done:
  - The clean 2-pass full run (SUMM=0, then SUMM=1) over all 70 functions.
  - The planted-bug control (`python big.py plant 4`).
  - The final table via aggregate_pv3.py.
  - The final REPORT.
- Partial counts only: 70 typed functions, 11 of them public (6 flagged earlier plus the 5 ngeohash functions after the export-detection fix). Roughly 50 of the 70 are PROVEN across the partial runs, against 28 of 61 in PV2. This is not a verified number.
