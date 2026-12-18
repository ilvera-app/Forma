# PASS LINES (written 2026-11-22 BEFORE the final run; not changed afterwards)

Dev runs (seed 101 only, files dev1-3.json) were used to build the code. The final run uses seeds 1, 2, 3 (never used before).

Final run: `python run.py final.json 1,2,3 --drift <configs>` with
branching 4: 16, 64, 256, 1024, 4096 functions; branching 8: 64, 512, 4096 functions;
grouping meaning (modules = functions that do similar things, built by balanced k-means) and random (control);
vectors blur (512 numbers, hashed cell code, parent = sum of children) and sharp (counting sketch, parent = sum of children, a look reads 4 numbers).
Both are FIXED methods (nothing learned).

Numbers below = average over the 3 seeds. "Looks" = child vectors looked at per lookup. Brute force = reading all N functions.
Task A = "the function that behaves like B must now behave like B'" (exactly one target).
Task B = "every function that uses behaviour B as a part" (one or more targets).
Blur uses beam 4 for task A in the pass lines (other beams are reported too). Sharp keeps every child that says "maybe", at most 8.
Task B: both kinds keep every child that says "maybe" (no cap), so missing targets can only come from the vectors.

A vector kind PASSES the owner's claim only if ALL lines below pass for grouping = meaning, for branching 4 AND branching 8:

- P1 accuracy kept: task A found% at 4,096 functions is within 5 points of found% at 64 functions.
- P2 accuracy high: task A found% is at least 95% at every size.
- P3 cost like depth: task A looks per lookup at 4,096 <= 1.25 x (depth at 4,096 / depth at 64) x looks at 64,
  AND looks at 4,096 <= 5% of brute force (205 looks).
- P4 no wrong edit: 0 wrong targets accepted, in every run, both tasks, before and after drift (checked by a second, independent evaluator).
- P5 task B kept: task B recall at 4,096 within 5 points of recall at 64, AND recall at least 95% at every size,
  AND looks per lookup <= branching x depth x (average targets + 1) at every size.
- P6 drift cost: after 100 random edits, nodes updated per edit = depth + 1 (only the edited path),
  AND incrementally updated vectors equal a full recompute (sharp: exactly equal; blur: max difference < 0.001).
- P7 drift accuracy: after the 100 edits, task A found% on all queries within 5 points of before,
  AND task A found% on the edited functions within 5 points of before, AND task B recall within 5 points of before.

Random grouping is a control only (no pass line). If a line fails, the report says FAIL for it, no softening.
