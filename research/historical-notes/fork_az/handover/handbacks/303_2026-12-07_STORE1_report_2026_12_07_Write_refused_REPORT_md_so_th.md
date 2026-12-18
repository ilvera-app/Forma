time: 2026-12-07T23:07:30.711Z
source: agent-a3c9c3c8315706f4d.jsonl
(helper output, saved verbatim; not owner text)

# STORE1 report (2026-12-07). Write refused REPORT.md, so this is the full report. Design: fork_az/guided/store1/DESIGN.md. Pass lines: store1/PASS_LINES.md (written before any result).

## What I did
- Read the farm, G2, night2/a and night2/b formats.
- Research: 3 web searches (summaries only): Stitch (arXiv 2211.16605), Parquet encodings, xor/binary-fuse filters. The rest is from memory (said so in DESIGN.md).
- Built store.py: content ids, behaviour classes, fingerprint columns (dictionary + codes), sources with twin delta, intent entries, VERIFIED flag + recipe + hash, hash-chained append-only log, full verify, sample verify with quarantine, read API (find, counts, fingerprints, source, entry, version).
- Real data: 12,027 unique units (G2 12,559 minus 775 same-text repeats, plus 243 python units appended as a second segment). Synthetic: 100,000 units made from real rows.

## Table
| Line | Result | Verdict |
|---|---|---|
| S1 size, 5x or more smaller than now (15,590 B/unit) | Exact, cold (built): 5,942 B/unit = 2.62x. Exact, hot (mmap): 8,681 B/unit = 1.80x | FAIL |
| S1 other forms (sizes added from the built file; NOT rebuilt, NOT answer-tested) | 32-bit tags: 3,706 B/unit = 4.2x. 16-bit tags: 2,588 B/unit = 6.0x. Only a filter, can give false matches | tag32 FAIL; tag16 untested proposal |
| S1 at 100k synthetic (fingerprints, exact, cold) | 4,137 B/unit vs 14,904 raw = 3.6x (synthetic is kinder than real) | FAIL on 5x |
| S2 exact = brute force, 500 queries, real 12k | 500/500 identical. Count mode 200/200, per-unit counts and strict-removal mask identical | PASS |
| S2 at 100k synthetic | 500/500 (258 non-empty). Count mode 200/200. Brute force on regenerated raw uint64 | PASS |
| S2 at 1M | NOT RUN | not measured |
| S3 lookup 20 rows at 100k, median and p99 < 50 ms | Run A (500 mixed): median 19.0, p99 48.0, max 403 ms (cold). Run B (20 rows from one unit, slow kind): median 25.3, p99 51.5. Count mode >=15 of 20: median 44.4, p99 65.5. PC at 100% load, my job Idle, so noisy | Median PASS; p99 pass in A, FAIL in B. NOT a clean pass |
| S3 at 12k real | median 4.7 ms, p99 14.4 ms | no line |
| S4 200 byte flips, full verify | 200/200 caught | PASS |
| S4 load-time 5% sample check | 4 of 90 fp.bin flips (4.4%). Not protection; only full verify is | reported |
| S4 control: unprotected reader | silent on 194 of 200 flips | test is real |
| S5 memory | Build of one 65,536-class segment about 2.0 GB (sampled). 100k queries 0.9 GB peak. 1M not run | PASS for what ran |
| S6 round trip | 12,027/12,027 sources and fingerprint rows identical | PASS |
| S7 build time | real 12k 67 s (+1.4 s python); 100k synthetic 191 s incl. data making; 1M not run | reported |

## 1M: not run
The PC was at 100% CPU from other jobs and my job is Idle: about 1 CPU-second per minute, not even 1 of 16 segments done. I stopped and deleted it. Extrapolation only: about 4 GB, about 30 CPU-minutes build, lookup about 0.2 s (scan design; an inverted index per probe would fix it, NOT built).

## Why 5x fails
27% of real fingerprint cells are one-of-a-kind 64-bit hashes: 53.8 of 71.5 MB (about 4.5 KB/unit). Exact equality needs all bits, so exact cannot go below about 2.7x here. Repeated part shrank a lot (codes 40 to 7.5 MB with sorting + zip; dictionary 6.7 MB). Going lower needs 16/32-bit tags plus re-check of hits by running the unit: proposal, false matches not tested.

## Other findings
- Sources are only 3% of the store (179 B/unit). Twin delta helped 1,643 units, saved 6%. Stitch-style sharing of top-level pieces shares only 0.6%. Not worth more work.
- 775 same-text units stored once; the second package name is lost. Fix: "also in" list, not done.
- Intent entries: cube, twin, agree %, n_diff built (twin searched within segment only). Laws NOT computed (laws_known = false). Concept = unit name.
- VERIFIED recipes copied from G2/K1 docs; no unit re-run. Sample re-run on load is a hook only.
- Not built: Bloom/xor prefilter, LSH, product quantisation, inverted index.

## Storage or compute bottleneck? (night2/b res.jsonl, 440 BUILD runs)
Mean per target at about 2,200 pieces: 0.62 s + 7.9 s pair search + 7.1 s other = 15.6 s (median 11.9, max 62.7). Pair search is 19.5 ms per 1,000 pairs and grows like pieces squared.
| Units | Store lookup | Pair search per target (EXTRAPOLATED) | Raw fingerprints now |
|---|---|---|---|
| 12k | 5 ms (measured) | about 250 s (240 targets about 17 h) | 0.19 GB |
| 100k | 19-25 ms (measured) | about 4.4 h | 1.5 GB |
| 1M | about 0.2 s (guess) | about 18 days | 15 GB (no fit in 3 GB RAM) |
Compute (search over compositions) is the real cost from about 12k units, 4 to 6 orders above lookup. Storage matters only for RAM at 1M+, and the new store (4 to 6 KB/unit, mmap) fixes that. To do (proposals, untested): (1) prefilter pieces with count mode and limit pairs; (2) cache every verified composition as new classes so a pair runs once ever; (3) keep the existing type/shape filter.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\store1\)
store.py, build_real.py, test_real.py, test_corrupt.py, synth.py, lat100k.py, measure_src.py, DESIGN.md, PASS_LINES.md, logs, db_real (71 MB), db_100k (414 MB, deletable). I did not change g2, night*, e2e, pv4 or the Lean kernel. My processes are closed. No unit code was run.

## Verdict
Exact and correct: yes (identical to brute force on 1,000 queries at 12k and 100k; 200/200 corruptions caught). Efficient: only 2.6x smaller, not 5x. 100k lookup median about 20-25 ms, p99 on the line. Compute, not storage, is the wall.
## 3 best next ideas
1. Tag16 filter plus run-to-confirm; test false-match rate on real data (could give 6x).
2. Composition cache plus partial-match prefilter.
3. Inverted index per probe for 1M, and a 1M run when the PC is quiet.
## Drop this line if
Tag16 false matches slow the pipeline, or pair search is cut by other means so memory never passes about 20k units.

