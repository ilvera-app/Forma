time: 2026-12-07T22:47:43.902Z
source: agent-a3c9c3c8315706f4d.jsonl
(helper output, saved verbatim; not owner text)

# STORE1 report (2026-12-07). Write refused REPORT.md, so this is the full report. Design: fork_az/guided/store1/DESIGN.md. Pass lines: store1/PASS_LINES.md (written before any result).

## What I did
- Read the farm, G2, night2/a and night2/b formats.
- Research: 3 web searches (summaries only, no full pages): Stitch (arXiv 2211.16605), Parquet encodings, xor/binary-fuse filters. The rest of your research list is from memory, and DESIGN.md says so.
- Built the store in store1/store.py. It has content ids, behaviour classes, fingerprint columns (dictionary + codes), sources with twin delta, intent entries, a VERIFIED flag with recipe and hash, a hash-chained append-only log, full verify, sample verify with quarantine, and a read API (find, counts, fingerprints, source, entry, version).
- Real data: 12,027 unique units. That is G2 12,559 minus 775 same-text repeats, plus 243 python units appended as a second segment. Synthetic: 100,000 units made from real rows (copies and changes).

## Table
| Line | Result | Verdict |
|---|---|---|
| S1 size, 5x or more smaller than now (now = 15,590 B/unit, H.npy + prep.json) | Exact, cold (built): 5,942 B/unit = 2.62x. Exact, hot (mmap, no zip): 8,681 B/unit = 1.80x | FAIL |
| S1 other forms (sizes added up from the built file; NOT rebuilt, NOT answer-tested) | 32-bit tags for one-of-a-kind values: 3,706 B/unit = 4.2x. 16-bit tags: 2,588 B/unit = 6.0x. Both are only a filter and can give false matches | tag32 FAIL; tag16 untested proposal |
| S1 at 100k synthetic (fingerprints only, exact, cold) | 4,137 B/unit vs 14,904 raw = 3.6x. Synthetic has fewer one-of-a-kind values than real data, so it flatters the store | FAIL on 5x |
| S2 exact = brute force, 500 queries, real 12k | 500 of 500 identical (254 non-empty, 246 empty). Count mode 200 of 200, per-unit counts identical, strict-removal mask identical | PASS |
| S2 at 100k synthetic | 500 of 500 (258 non-empty). Count mode 200 of 200. Brute force regenerates the raw uint64 rows and compares them | PASS |
| S2 at 1M | NOT RUN (see below) | not measured |
| S3 lookup of 20 rows at 100k, median and p99 both under 50 ms | Run A (500 mixed queries): median 19.0 ms, p99 48.0, max 403 (first query, cold). Run B (20 rows from one unit, the slow kind, 300 queries): median 25.3, p99 51.5. Count mode "at least 15 of 20": median 44.4, p99 65.5. The PC was at 100% load from other jobs and my job ran at Idle, so times are noisy | Median PASS. p99 passes in A (48.0) and fails in B (51.5). NOT a clean pass |
| S3 at 12k real | Median 4.7 ms, p99 14.4 ms | no line |
| S4 corruption, 200 random byte flips over all files | Full verify caught 200 of 200 | PASS |
| S4 load-time sample check (5% of blocks) | Caught 4 of 90 flips in fp.bin (4.4%). The cheap check is NOT protection; only full verify is | reported |
| S4 control: unprotected reader | Opened 194 of 200 flipped files with no error | test is real |
| S5 memory | Building one 65,536-class segment: about 2.0 GB (sampled working set, not an exact peak). Queries at 100k: 0.9 GB peak. 1M not run | PASS for what ran |
| S6 round trip | All 12,027 sources identical (canonical text). All 12,027 fingerprint rows identical | PASS |
| S7 build time | Real 12k: 67 s, plus 1.4 s to append python. 100k synthetic: 191 s including data making. 1M: not run | reported |

## 1M: not run
- I started the 1M build. The PC was at 100% CPU from other jobs and my job is at Idle. It got about 1 CPU-second per minute and had not finished 1 of 16 segments. I stopped it and deleted it.
- Extrapolation only (labelled): fingerprints about 4 GB, build about 30 CPU-minutes, lookup about 10x the 100k time (about 0.2 s).
- The lookup scans one column per row. An inverted index per probe would fix that. I did NOT build it, because the scan is fast enough up to 100k.

## Why 5x fails (honest size finding)
- 27% of all real fingerprint cells are one-of-a-kind output hashes. Nobody else gives that answer on that input. They are 64 random bits each.
- They make 53.8 MB of the 71.5 MB store (about 4.5 KB per unit). Exact equality needs all 64 bits, so exact cannot go below about 2.7x on this data, whatever the format.
- The repeated part shrank a lot: codes 40 MB to 7.5 MB (sorting + zip), dictionary 6.7 MB.
- A smaller store needs a trade. Keep 16 or 32 bits of the one-of-a-kind values and re-check every hit by running the unit (the pipeline runs candidates anyway). This is a proposal. I did not test false matches.

## Other findings
- Sources are only 3% of the store (179 B/unit). Twin delta helped 1,643 units and saved 6%. Sharing top-level code pieces between sources (Stitch-style hash-consing) shares only 0.6%. Not worth more work now.
- 775 G2 units have the same text as another unit. They are stored once, and the second package name is lost (provenance gap). Fix: add an "also in" list. Not done.
- Intent entries: cube, twin, agree % and n_diff are built. Twin is searched inside the segment only. Laws are NOT computed (field 0, laws_known = false). Concept is the unit name only.
- VERIFIED recipes are copied from the G2 and K1 docs. I did not re-run any unit. Re-run of a sample on load is a hook only, not built.
- Not built: Bloom/xor prefilter, LSH, product quantisation, inverted index. LSH and quantisation are approximate, so they are wrong for exact answers.

## Storage or compute: which is the bottleneck? (from night2/b res.jsonl, 440 BUILD runs)
- Mean per target at about 2,200 pieces: 0.62 s (run every piece) + 7.9 s (pair search) + 7.1 s (other) = 15.6 s. Median 11.9 s, max 62.7 s.
- Pair search costs 19.5 ms per 1,000 pairs. Pairs grow like pieces squared (read from search.js).

| Units | Store lookup | Pair search per target (EXTRAPOLATED, square law) | Raw fingerprints now |
|---|---|---|---|
| 12k | 5 ms (measured) | about 250 s (240 targets about 17 h, one core) | 0.19 GB |
| 100k | 19 to 25 ms (measured) | about 4.4 h | 1.5 GB |
| 1M | about 0.2 s (guess) | about 18 days | 15 GB (does not fit 3 GB RAM) |

- Compute (search over compositions) is the real cost from about 12k units on. It is 4 to 6 orders of magnitude above lookup.
- Storage matters only for RAM at 1M or more. The new store (about 4 to 6 KB/unit, memory mapped) fixes that part.
- What to do (all proposals, untested):
  1. Do not search all pairs. First use the store's count mode to keep only pieces that agree with the target on some example rows, and limit pairs to those.
  2. Cache every verified composition (pair ids to output fingerprint) as new classes in the store, so a pair runs once ever.
  3. Keep the type/shape filter the search already has.

## Files (all in C:\Users\ilver\Desktop\AI\fork_az\guided\store1\)
- Code: store.py, build_real.py, test_real.py, test_corrupt.py, synth.py, lat100k.py, measure_src.py.
- Docs and logs: DESIGN.md, PASS_LINES.md, synth_100k_q.log, db_100k_query.json, db_100k_build.json.
- Data: db_real (71 MB real store), db_100k (414 MB synthetic; can be deleted).
- I did not change g2, night*, e2e, pv4 or the Lean kernel.
- All my processes are closed.
- I ran no unit code, so no node --permission run was needed.

## Verdict
Exact and correct: yes. Results were identical to brute force on 1,000 queries at 12k and 100k, and 200 of 200 corruptions were caught. Efficient: only 2.6x smaller, not 5x, because of one-of-a-kind hashes. The 100k lookup median is about 20 to 25 ms but p99 is on the 50 ms line. Compute, not storage, is the wall.

## 3 best next ideas
1. Tag16 filter plus run-to-confirm. Test the false-match rate on real data (could give 6x).
2. Composition cache plus partial-match prefilter, so pair search shrinks and never repeats.
3. Inverted index per probe for 1M, and a 1M run when the PC is quiet.

## Drop this line if
- The tag16 test shows false matches that make the pipeline slower, or
- The pair search is cut by other means so memory never passes about 20k units.

