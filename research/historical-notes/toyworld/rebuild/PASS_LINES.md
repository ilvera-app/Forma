# Pass lines: READ + REBUILD toy test (written BEFORE the final run; not to be changed after)

Written 2026-11-22 after building and trying the scripts on a DEV set only (tag dev: 20 repos, seed 1).
The final run is `sh run.sh final 150 777` (tag final: 150 new repos, seed 777, never run before this file was written).
Language: the engine.ts / splitter language (x, y, constants 0..3, add, if; wrap at 256). No mul, no lt.
Builder: the trained splitter of toyworld/splitter (imported, not changed), k=1 first, then k=2, 4, 8 for wishes still open.
Numbers below are from the FINAL run only. Evaluator A = direct interpreter (verify.ts), evaluator B = inline + core.ts behavior2.

1. READ. The root wish equals the old outside behaviour: 0 mismatches (all public functions and all edits, both evaluators).
2. (a) EXACT. Wrong rebuilt public functions = 0 with evaluator A, 0 with evaluator B, 0 A/B disagreements,
   and 0 in the builder's own check (whole planning, alone planning, edits). Any wrong program = FAIL of the whole test.
3. (f) VISIBLE CAN'T. Every public function is either correct or written as CANT. CANT count <= 2% of all public functions.
4. (b) NO OLD CODE. (i) 0 old names (lib.*, helpers.*) in the new code; (ii) the builder ran while the old code
   folder was moved out (run.sh prints "data/old exists now: no"); (iii) old library/helper code as used (inlined calls of >= 5 parts)
   found verbatim inside the new code: <= 5% of such pieces (small hits are expected by chance: the vocabulary is tiny; the
   unrelated-repo control is printed next to it).
5. (c) DIFFERENT STRUCTURE. New public programs identical to the old inlined program: <= 5%.
   Old subtrees of >= 5 parts found in the new code: <= 10%.
6. (d) SHARING. Whole-repo planning vs each public alone: total checks whole < total checks alone,
   whole <= alone in at least 90% of repos, and helper pieces whole <= 0.95 x helper pieces alone.
7. (e) EDIT. Every edit is correct (or visible CANT, at most 1). Lines of all OTHER public functions and of every helper they use:
   0 changed (byte-identical). 0 dangling references. Other public functions still exact after the edit.
   Checks for the edit <= 10% of the checks to re-plan the whole edited repo.
8. CPU time of the final run under 60 minutes.
