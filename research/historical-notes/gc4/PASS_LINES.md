# GC4 PASS LINES (written BEFORE any GC4 number; not changed after)

Question: does the c-twin bug finder (GC2/GC3) find REAL bugs in real library code, and how often does it
raise false alarms on real code that in1 judged clean?

Sets (the 20 frozen libraries in rb1/repos, the 181 functions of e2e/SUMMARY_run11, original code as-is)
- BUGGY = every function that holds a bug in1 confirmed real (REAL-INSIDE or REAL-OUTSIDE), named by in1
  (in1/INTENT.md, in1/intent/*.json, e2e graph bug_flags). Cross-function facts ("quote/parse",
  "stringify/parse") are put on the function where in1 says the fault is. The list is fixed before any arm runs.
- CLEAN = all other functions of the 20 libraries.
- Shown to the arms: the function text, its own leading comment (if any), 3 examples taken from the locked
  cp1 recording of that function (real outputs of the original code; never one of in1's bug inputs).
  Nothing else (no in1 facts, no README) is used during search.

Arms (gc2 code copied into gc4/, frozen gc2 settings, budget 200 node calls per function, every call counted)
- btwin (no learning): every twin, in list order.
- ctwin (frozen Qwen2.5-Coder-0.5B): only twins with delta > tau = 2.5 (gc2's frozen value for budget 200),
  highest first.
- Both arms use the same input list (gc2 "b" hand list, extended so it can make the argument types real
  code takes: values copied from the function's own recording for object/array/other arguments). gc2's
  learned input model "c" cannot make these types, so it is not used; the paired gap then measures only the
  learned twin choice (gc2's "ctwin_b", 0.879 on bm1 test).
- Output per function: "no bug", or a claim = (twin, concrete input where code and twin differ).

Grading (my judge, written from in1's facts, before any run)
- A claim on a BUGGY function is a FIND only if in1's intent facts (or the library's README/tests) say the
  ORIGINAL code's output on the claimed input is wrong. A claim whose input is fine for the original
  (the twin is just a different, wrong program) is a WRONG CLAIM, not a find.
- A claim on a CLEAN function is a FALSE ALARM, unless the hand check against README/source shows the
  original really is wrong on that input; then it is a NEW REAL BUG (listed by name, checked by hand).

Lines
L1 Main numbers reported for both arms: finds / BUGGY, false alarms / CLEAN, with binomial SE, and paired
   ctwin - btwin with paired SE, on both sets.
L2 "c-twin finds real bugs" is said ONLY if ctwin finds > 2 SE above 0 AND ctwin's false-alarm rate is
   below its find rate by > 2 SE. Otherwise written plainly as "does not find real bugs" (or "finds k of n").
L3 Every find and every miss on BUGGY is looked at and described in words (what the bug really is, and
   whether a one-edit twin can express its fix). Every claim on CLEAN is looked at by hand.
L4 Kind of bug: for each BUGGY function, say whether the fix is a one-edit slip from the gc2 twin list. If
   most are not, say so plainly with examples.
L5 Rules: OMP_NUM_THREADS=2, Idle priority, at most 2 project processes, hard timeout on every node call
   (200 ms per function call + a process timeout), nothing edited outside gc4/, no GPU, no network,
   no leftover processes.
L6 Sanity: before any score, each loaded shown function must reproduce its 3 examples (shown == recording);
   functions where it does not are listed and dropped from both arms (not hidden).
