# bigwish1 pass lines (written BEFORE the final runs; never changed afterwards)
Sets: big 40 = same fixed 40 data1-test programs (size 26-40) as scale1; hid 60 = same 60 of core1 hidden. Model: scale1 W2D3. Noise about +-3 programs.
A0 = mean of its two runs (built on big 40). WRONG = built but different from hidden program, counted as in scale1.
Q1  A0 reproduces scale1: big-40 built between 4 and 10 in each run, 0-1 WRONG.
Q2  A1 (100 s, 5x budget): big-40 built >= A0 + 6 -> "time is the blocker". Fewer -> "time alone is not the blocker".
Q3  A2 (oracle first move, measurement only): big-40 built >= 2 x A0 -> "the first move matters a lot". A2b likewise for 2 levels.
Q4  A3 (learned value, wish-only, proposal): big-40 built >= max(2 x A0, A0 + 6) in the best of its runs AND mean of runs also >= A0 + 6, with 0 WRONG on big 40 and on hid 60.
Q5  A3 hid-60 built not worse than A0 hid-60 by more than 3 programs.
Q6  A3 mean ms per program on hid 60 not more than 1.5 x A0.
Q7  Any arm with a WRONG count > 0 is NOT called good, whatever its built count.
Q8  A4 (if run) judged with the same rules as Q4/Q5.
