# m14b: aimed edge questions in the whole-project loop's own checker (2026-11-24 day)
(Written by a helper agent; saved by the main session. Partial: only the layer set ran in full; other sets are small subsets.)
- The loop's OWN generator now asks string lengths around every number literal, fixed lengths, subnormals (5e-324 .. 4.4e-308) and float neighbours, crossed; used both in acceptance rows and in the final root check. Judge sets never used.
- Layer (full, 58 graphs): 63.2% built and right (m14 64.7%), WRONG 1 (m14 4): the string-length and subnormal families are gone.
- Subsets of long100/union4/union10/union20: 1,066 roots, 0 WRONG (m14 had 2 there), built share not lower.
- The 1 WRONG left is a NEW family: a literal inside a CALLEE (f6 = ... - 10) is invisible to the root's questions; proposal: take literals from the inlined body incl. callees.
Files: model/m14b/ (ts/edgegen2.ts, ts/srv.ts, out/final/*.jsonl).
