time: 2026-12-07T18:39:21.194Z
source: agent-a926f0b9afac82d64.jsonl
(helper output, saved verbatim; not owner text)

X1 is finished. It fails both parts, so the line is dropped under the pass lines in g1/PASS_LINES.md, which I did not change. This replaces my earlier partial hand-back. The full report is in C:\Users\ilver\Desktop\AI\fork_az\guided\x1\REPORT.md.

**(a) Unsolved night2/b targets (strict set).** Of 240 targets, 71 are solved and 169 are not.
- 16 have one memory piece that already works but was not picked. This is class A.
- 23 have a near piece with glue or an edit missing. This is class B, 13.6% of unsolved, against the 20% line.
- 102 have no near piece.
- 28 are hardly expressible with these text inputs.
- Hand labels on the 23 class B targets:
  - 12 are a different algorithm on edge cases.
  - 4 need a text replace after the piece.
  - 3 need a text edit before the piece.
  - 2 are a character-set change.
  - 2 need a catch-error-return-constant.
- The most any one glue is shared is 4 targets, against the 5 needed. FAIL.
- Class A is the useful finding. 15 of 16 fit all 20 examples, along with 1 to 344 twin pieces. A single input where the twins disagree would settle it, and the exact judge can supply that input without a human.
- I hand-checked all 23 B and all 16 A, plus 20 each of C and D. The line between B and C is soft: a few C targets are close relatives of a memory piece.

**(b) Separable bug pairs in the eval half (md5 of package name even).** The eval half has 470 pairs, and the E6 breaker separates 212 of them.
- 20 of 212 (9.4%) are reached by 2 or fewer catalogue edits and equal to the real fix under the full E6 breaker. 19 need one edit and 1 needs two. The line is 25%. FAIL.
- Reached edits are almost all "remove a check": delete a statement, drop a guard, drop a condition, and similar.
- 24 pairs have no separating input in the 2,500-input probe stream, so I counted them as not reached.
- In 41 pairs my 25 s mutation time cap cut the search, so 9.4% is a lower bound for the 70-site cap I used.
- Control (a parent paired with another pair's fix): I ran only the first 58 of 212, because it was slow. It reached 3 of 58 (5.2%), not about 0. The same 58 real pairs reached 8 of 58 (13.8%). The control hits are probe blind spots, so the 9.4% is itself somewhat too high.
- I hand-checked 20 of 20 reached pairs. They are plausible small fixes, but equality is shown on probes only.

**What a teacher, hint or tool could act on:**
- An extra distinguishing input to choose between twin pieces (class A). The judge can do this.
- A "try deleting each guard or statement" repair tool. It reaches about 1 pair in 10.
- Nothing I found needs a human teacher.

**Next ideas (untested):**
1. Test twin disambiguation on the 16 class A targets, counting how many extra judge inputs solve them.
2. Retest the delete-a-guard tool on planted bugs with a stronger probe set, to remove the 5% control noise.
3. Grow memory and use the examples to pick twins, and skip glue.

**Drop this line if** a stronger probe set still gives under 25% reached with control above 2%, or twin disambiguation fixes fewer than half of class A.

**Safety.** Third-party code ran only under node --permission (read-only, no child processes, cleared environment, network blocked) at Idle priority, one process at a time. There were no downloads. I did not touch e2e/, pv4/, night*/, the Lean kernel or Ilvera OS. All my processes are stopped.

Files are in C:\Users\ilver\Desktop\AI\fork_az\guided\x1\:
- REPORT.md
- a_classes.py
- a_unsolved.json
- a_outputs.json
- b_glue_labels.json
- mutate_x1.js
- harness_x1.js
- run_x1.py
- verify_x1.py
- analyze_b.py
- x1_real.jsonl
- x1_real_ver.jsonl
- x1_ctrl.jsonl
- x1_ctrl_ver.jsonl
