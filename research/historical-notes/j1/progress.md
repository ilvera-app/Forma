# J1 progress
- 22:25 PASS_LINES.md written (before any model/test number).
- 22:30 static reach: 17/213 test bugs (library 4728 codes from 12.6k history edits of non-test repos). dev 10/25 small single edits.
- 22:35 judge oracle: 11/11 prepped reachable test bugs pass with the exact fix.
- 22:49 CPU hit 99% (tests+data+train together); fixed by core affinity in start.ps1 (max 10 of 16 cores).
- 23:05 EARLY R0 (2928 ex, 6 ep): exact fix in top30 2/14 reachable test; hand rule 0/14; dev 0/10 top30.
- 23:22 EARLY judge top30 reachable subset: R0 test-pass 3/14 (hand look: 2 real [minimist x2 = exact], 1 overfit [html-encoding-sniffer drops lowercase tags]); hand rule 0/14 (2 truncated by time budget).
- 23:25 full examples built (12.8k); R0 full + SHUF training; train-bug envs for practice being prepared.
- 00:03 full R0 offline: test top30 0/15, top300 4/15; SHUF 1/15, 1/15. Kill signal sent.
- 00:05 DROPPED by main. Practice never run. All J1 processes stopped; work/, envs/, npmcache/ removed. REPORT.md written.
