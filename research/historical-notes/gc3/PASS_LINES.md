# GC3 PASS LINES (written BEFORE any GC3 number; not changed after)

Question: does the GC2 "c-twin" gain on bm1 T4 (0.864 vs 0.50) come from the frozen code model
REMEMBERING public code, or does it also work on code it cannot have seen?

Sets (all T4 format, graded by a COPY of the bm1 T4 grader logic in gc3/)
- ORIG    = bm1 T4 test, unchanged (66 items, 33 bug / 33 ok).
- RENAMED = the same 66 items. Every name the code declares (functions, helpers, variables,
            parameters) renamed to neutral names (f, h1.., v1..). Code comments removed, the doc text
            reworded by hand, names in it replaced. Same logic: renamed shown and renamed original
            must give the same outputs as the old ones on all examples + >= 200 inputs (checked).
- FRESH   = about 80 new JS/TS utility functions written now in gc3 (parsing, formatting, math,
            string, array helpers; 5-30 lines; short doc; 3 hand examples). Half get one planted
            one-edit bug made with bm1's mutant rules (copy of gen/mutants.mjs site list); half clean.
            For a bug item: the 3 shown examples agree with the buggy code, and at least one input
            shows the bug. The functions are written before any arm is run on them and are not edited
            after (only build errors may be fixed, before any score).

Arms, run UNCHANGED (copied gc2 code, frozen gc2 settings: tau = 2.5 at budget 200, gc2 c-model):
- btwin (no learning), ctwin (frozen Qwen2.5-Coder-0.5B choice). Budget 200 node calls per item.

Lines
L0 Reproduce: ctwin@200 on ORIG = 0.864 and btwin@200 = 0.500 (gc2 numbers), within 1 SE.
   If not, the copy is broken and no other number is trusted.
L1 FRESH main: ctwin - btwin (paired) > 2 paired SE on FRESH  -> "gain survives on fresh code".
   Otherwise written plainly: "gain does not survive on fresh code".
L2 RENAMED main: ctwin - btwin (paired) > 2 paired SE on RENAMED -> "gain survives renaming".
L3 Memory check: ctwin(ORIG) - ctwin(RENAMED), paired over the same 66 items. A drop > 2 paired SE
   = "the score depends on remembered names/text". FRESH vs ORIG ctwin (unpaired SE) is reported;
   a drop > 2 SE is written as "lower on fresh code" (it may be memory OR the fresh set being harder;
   the btwin number and the twin-coverage number on each set are reported to tell these apart).
L4 Set checks pass before any arm runs: FRESH has 40 bug / 40 ok (or the closest even split),
   every bug item has 3 agreeing examples and a known breaking input; RENAMED equivalence check passes.
L5 Look at 5 right and 5 wrong cases on FRESH/RENAMED by eye; listed in REPORT.
L6 Every number with n and binomial SE; paired gaps with paired SE; gaps under 2 SE = "no difference".
L7 Rules: OMP_NUM_THREADS=2, Idle priority, at most 2 processes, hard timeouts on node calls,
   no GPU, no network, nothing edited outside gc3/, no leftover processes.

Not claimed (stated now)
- FRESH code is new text, but small utility functions look like common public code. "Cannot have
  seen" means this exact text; the model has seen similar ideas.
- RENAMED keeps string literals and logic, so it removes names and comments, not all memory.
