# PASS LINES for model/real (R1: real data), written 2026-11-24 BEFORE the final runs
Data: 5 asked repos (date-fns, ky, swr, trpc, zod) + 4 extra public TS libraries (es-toolkit, remeda, radash, change-case; owner/coordinator allowed more code if the 5 gave too few pure functions).
P1  >= 1,000 kept real functions, each with mined statements (at least one statement besides "never fails"/"result is a <type>"... counted separately: report both numbers).
P2  Statements: 0 refuted on a SECOND fresh input set (new seed, build.ts); refuted share must be <= 1%. Refuted statements are dropped, the share is reported.
P3  Every function found is either kept or skipped WITH a reason; found = kept + skipped, per repo (table adds up).
P4  Every realised cut (core-set expression) equals the original on the whole table + 300 fresh inputs: 0 mismatches. Mismatching cuts are demoted to "open" and counted.
P5  Split by repo FILE: no file appears in both train and held-out; held-out about 20% of files.
P6  Black box: READ / mining only call the function; the lifter is the only reader of the code and is used only for the cut and the missing-feature label (scan: probe.ts, bbmod.ts, mine.ts do not read function text).
P7  Look at 3 graphs by eye and describe them in plain words; look at 10 random statements and 10 random skips by eye (numbers can be wrong).
P8  Runs end without silent drops: functions killed for hanging are recorded as skips with the reason.
