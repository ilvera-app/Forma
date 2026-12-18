# T2 PASS LINES (written BEFORE any result, 2026-12-06)
World: ops add sub mul and or xor andn shl shr sar slt sltu neg not; leaves: inputs + consts 0 1 2 3 4 -1 W-1 and bit patterns 55/33/0F. Cost = op count in the expression tree (leaves free), also weighted (mul=3) and depth. Judge = full table at small width, then exhaustive at 8 bit (and 16 bit for unary) and random+boundary at 32 bit.
Tasks: ~30 classic Hacker's Delight style functions, each with a hand-written textbook formula (itself checked by the judge).
Budget: one process, <= 1.2 GB, <= 10 min CPU per group.
- T2-a: engine finds a program that passes the wide check for >= 14 of the tasks.
- T2-b: for those found, cost (tree op count) <= best known textbook cost for >= 10 tasks.
- T2-c: control A (no behaviour dedupe, same memory cap, same candidate budget) finds <= half as many as the engine; control B (random programs, same candidate count) finds fewer than the engine.
- T2-d: any "cheaper than known" claim only counts if it passes 8-bit exhaustive, 16-bit (unary), and 32-bit random+boundary, and does not depend on width constants. Otherwise it is reported as artefact. A failure of any line is reported as failure.
- Also report which tasks are hard and why (size wall).
