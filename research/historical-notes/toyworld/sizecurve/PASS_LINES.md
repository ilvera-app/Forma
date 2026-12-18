# Pass lines: SIZE CURVE test (written BEFORE the final run; not to be changed after)

Sizes (public functions per repo): 10, 100, 1,000, 10,000. Final run: 20 repos at 10, 10 at 100, 3 at 1,000, 2 at 10,000.
Seed 4242 (final). Dev runs (seed 1, small) are used only to debug scripts.
Same toy language and same trained splitter as toyworld/rebuild. Builder sees only public names + 256 numbers. Whole-repo planning.
Two independent checkers (A = direct interpreter, B = inline + core.ts behavior2) on the old code and the new repos (as text).

1. EXACT RATE at 10,000 within 1 point of the rate at 10 (rate = public functions rebuilt exactly, both checkers, / all).
   Also: exact rate at every size >= 99%.
2. WRONG = 0 at every size (builder, checker A, checker B, no A/B disagreement). One wrong program = FAIL.
3. VISIBLE "CANT": every function is correct or written CANT. CANT <= 1% at every size, and not growing more than 1 point from 10 to 10,000.
4. CHECKS PER FUNCTION at 10,000 <= 2 x the value at 10 (whole-repo planning).
5. READ: 0 mismatches between wish and old behaviour (public functions and edits, both checkers).
6. EDIT COST. 20 sequential edits per repo (5 for size 10), each one public wish changed.
   Every edit correct (or visible CANT, at most 1% of edits). Other lines changed = 0 (byte-identical, whole repo, checked at the end by the independent checker).
   Edit checks (median per edit) at 10,000 <= 2 x the median at 10 (not growing with repo size; may grow only with depth).
   Lines changed per edit (median) at 10,000 <= 2 x the median at 10 plus 2.
   0 dangling references. All other public functions still exact after the edits.
7. FINDING THE EDIT TARGET with sharp fingerprints (zoomview method, tree branching 8) over the rebuilt public functions:
   found 100% at every size, 0 wrong edits accepted, looks per find at 10,000 <= 5% of brute force (reading every function)
   and <= 3 x looks at 10 + 24 (depth growth only); also "every function that uses piece P" found 100%.
8. WALL TIME per function at 10,000 <= 3 x the value at 10. Memory (peak) at 10,000 under 6 GB per process.
9. NO OLD NAMES (lib.* helpers.*) in new code; builder ran with the old code moved out of the folder.
10. Whole run under about 60 minutes.
