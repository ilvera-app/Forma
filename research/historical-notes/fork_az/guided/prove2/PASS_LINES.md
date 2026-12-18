# PROVE2 pass lines (written 2026-12-08 BEFORE any PROVE2 number)
Goal: move stored knowledge toward 99.99% correct, honestly.
S1 Full T1 check (R,O,Z,E + fresh, as PROVE1 verifier) on all 10,136 T0+ G2 units and on all 2,447 old-pool pieces (1,191 never audited first). PASS: every unit checked, 0 left unchecked. Failing units are quarantined (never silently kept).
S2 T2: differential vs the ORIGINAL package (re-fetched from npm, no install scripts, deleted after use, <=10 GB) on probes + 3,000 new widened inputs. PASS: >= 50% of G2 units get a T2 verdict (match or mismatch). Mismatch = quarantine. Units without original = stay at T1.
S3 Twins: every same-fingerprint group re-checked on TWO fresh input sets (new seeds, 1,500 each). PASS: all groups checked; units that disagree with the majority are split out (quarantined as false twin). Report how many.
S4 Planted faults, NEW families never used before (hash-sparse, locale, async/timing, prototype pollution, state after N calls, Unicode normalisation, huge inputs). PASS: miss <= 0.5% at T1d (full tier stack, units only) and <= 0.2% at T2x (T1d + differential vs original). Misses per family reported; upper Wilson bound reported. Fault is counted only if an oracle (much bigger input set / environment) shows it really differs.
S5 THIRD independent audit: >= 3,000 units at T1+ drawn AFTER all fixes, different generator (gen3), different order (random shuffle), zones (not used before), random schedule. PASS: <= 3 bad of 3,000 (upper 95% bound <= 0.35%). Report Wilson interval and the sample size needed for 0.1% and 0.01%.
S6 >= 90% of G2 units at T1+ (T1 or T2) after the update. Export trust file to export/.
Honest: a sample cannot prove 99.99%; with 0 bad in n the 95% upper bound is about 3/n (n=30,000 for 0.01%).
Any miss is written FAIL with the number. No pass line moved after a number.
