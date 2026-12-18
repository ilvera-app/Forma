# GC5 PASS LINES (written BEFORE any GC5 run; not changed after)

Question: guess-and-check at the INTENT level. Guess rules a function should obey, check them by running,
claim a bug only when a rule the scorer believes is broken by a concrete input. Does it find the real bugs
in the 20 frozen libraries, with few false alarms on clean code?

Sets: same as gc4 (gc4/tasks/real.jsonl copied to gc5/tasks): BUGGY 16 (in1 real bugs), CLEAN 159.
The 6 leb128 read/readBn/write functions gc4 dropped stay dropped.
Shown to the arms: function text, its own leading comment, 3 recorded examples, the recorded input pool
(gc4 used the same pool), parameter names, sibling function names in the same library (for round-trip pairs).
No in1 facts, no README during search.

Honest note on the rule list: the rules are generic templates (no per-library rule), but they were written
AFTER reading the in1 and gc4 summaries, which name the kinds of the 16 bugs. So the list is not blind to the
bug KINDS. It is blind to the per-function facts and to bug inputs (no in1 bug input is used as a seed;
pool rows equal to an in1 bug input are removed, as gc4 did for examples).

Rule library (15 templates, fixed before any run): num_reject, range_reject, empty_ok, null_clean,
own_keys, roundtrip, idempotent, anchored, sign_format, type_stable, no_hang, trunc_reject, distinct,
not_self, out_range. Each = applicability test (from parameter kinds, example outputs, name, doc) + input
generator (seeds from examples/pool + fixed generic boundary values) + violation test on the output.
Up to 24 checks per rule per function.

Budget: 200 node calls per function, every call counted (a round-trip or idempotence check costs 2).
Hard limit 200 ms per call (2000 ms for no_hang), process timeout on every node run.

Arms (same budget):
 (a) all applicable rules, unranked: round-robin over rules in library order.
 (b) hand heuristic: a rule is believed if one of its fixed keywords appears in the function name,
     parameter names or doc; ranked by keyword hits.
 (c) frozen Qwen2.5-Coder-0.5B: score = log p(rule text | doc + examples + function, "// Note: ")
     - log p(rule text | neutral function). z = score - mean score of that rule on the train set.
     Believed if z > tau; ranked by z.
     tau is fit ONLY on a train set built from bm1 T4 TRAIN (100 functions, shown code and intended ref code):
     tau = the lowest value on a grid such that on T4 train the function-level alarm rate
     (the INTENDED ref code breaks a believed rule) is <= 5%. Fixed before arm c runs on the real set.
Output per function per arm: the list of (rule, first violating input) for every believed rule broken
within budget. Function counted as FIND if any claim is judged FIND; a clean function with any claim = ALARM.

Judge: gc4 judge4.mjs (in1 facts) for claims on BUGGY functions; every claim on a CLEAN function is checked
by hand and labelled: real bug inside documented use / junk-input behaviour / noise (rule does not fit).
A claim on a BUGGY function the judge does not accept = WRONG CLAIM (listed, looked at).

Lines
L1 Report per arm: finds/16, alarms/159 (before and after hand check), binomial SE; paired gaps c-a, c-b, b-a
   on score s = finds - alarms (per function +1 find, -1 alarm), with paired SE.
L2 PASS for arm c: finds >= 4/16 AND alarms <= 10/159.
L3 PASS for "learning helps": c beats a on (finds - alarms) by > 2 paired SE. Same test reported for c vs b.
   If not, written plainly as "does not beat".
L4 Every find, every wrong claim, every claim on clean code looked at and described in words.
L5 Rules: OMP_NUM_THREADS=2, Idle priority, at most 2 project processes, hard timeouts, nothing edited outside
   gc5/, no GPU, no network, no leftover processes.
L6 Sanity before any score: the original code must reproduce its 3 examples in the gc5 runner (as gc4 L6);
   functions that do not are listed. T4 train: shown and ref code must reproduce their examples where the
   label says ok.
