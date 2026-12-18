# propose1 pass lines (written BEFORE the final runs; never changed afterwards)
Written after development runs (strict oracle: hand 3 built / learned-lcat only 2 built; normal builder learned-lcat only: 8 built, 2 control-char WRONG) but before ANY final-table run.
Sets: big 40 = same fixed 40 data1-test programs (size 26-40) as scale1/bigwish1; hid 60 = same 60 core1 hidden. Model: scale1 W2D3. Noise about +-3 programs. Two runs per arm on big 40.
Arms: PROP=none (hand bank), learned (learned proposer replaces the hand bank for the slots it covers: lcat/cat cut, map source), both (union).
Oracle (measurement only): ORACLE=99 strict (true idea forced at every node) and ORACLE=98 (true idea forced only while the child wish is still the true sub-table).
"no legal move" = count of programs whose cant reason is "no legal move" (same as bigwish1: 31 of 40 for the strict oracle with the hand bank).

P1  Oracle arm: "no legal move" falls from 31 (bigwish1 figure; our own hand-bank re-run is reported next to it) to <= 10 with the learned or the both arm (mean of 2 runs, ORACLE=98; ORACLE=99 reported too).
P2  Normal builder, big 40: built (right) with the learned or both arm >= 2 x hand-bank baseline (mean of 2 runs each).
P3  WRONG: 0 in every arm, except the known control-character case ("\u0000" input, b: "" vs b: t), which is counted and reported separately. Any other WRONG = arm is not called good.
P4  Hidden 60: the arm's built is not lower than the hand-bank arm by more than 3 programs.
P5  Cost: mean ms per program on hidden 60 not above 1.5 x hand-bank arm.
P6  Built per size bucket (3-11, 12-25, 26-40; 41-60 if fresh programs can be made): the arm is not worse than hand bank in any bucket by more than 3 programs / 5 points.
P7  An arm with P2 met only by one run (not the mean of two) is NOT a pass (noise).
Verdict words: PASS only if the line is met as written; otherwise FAIL. No "partly".
