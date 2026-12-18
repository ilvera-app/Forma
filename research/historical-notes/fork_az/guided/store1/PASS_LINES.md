# STORE1 pass lines (written 2026-12-07 BEFORE any STORE1 number)

Question: can we store behaviour fingerprints + sources + intent entries far smaller, and still get EXACTLY the same answers?
"Current format" = what the pipeline reads today: g2/H.npy (uint64 x 1,863 probes per unit) + prep.json (src, names, pkg), measured in bytes per unit on the same units.
Real set = G2 H.npy rows (12,559 = old pool 2,447 + npm) + python farm units (k1/data/pypi). Synthetic = real rows duplicated/perturbed, to 100k and 1M.

S1 size: store (fingerprints + sources + meta + intent + checksums, everything) >= 5x smaller per unit than the current format on the real set. Also reported at 100k / 1M synthetic (sources are not synthetic: fingerprint part only there).
S2 exactness: "units consistent with k=20 example rows" returns IDENTICAL id sets to brute force on raw uint64 on 500 random queries, at 12k real, 100k and 1M synthetic. 100% or FAIL. Also "match count >= m" mode identical on 200 queries.
    Queries: half real (rows of a real unit, so >=1 hit), a quarter with one row changed (usually 0 hits), a quarter with 5-20 rows from mixed units.
S3 speed: lookup (20 rows, exact) at 100k units < 50 ms median AND p99 < 50 ms, one core. 1M reported, no line.
S4 corruption: 200 random byte flips over ALL store files (one flip, then check, then restore): full verify detects 200/200. Load-time sample check detection rate is reported honestly, no line.
S5 memory: process peak RSS <= 3 GB at 1M build and at 1M query (mmap), reported.
S6 round trip: every stored source decodes to exactly the original text (all real units), and every stored fingerprint row decodes to exactly the original uint64 row (all real units, and sampled synthetic).
S7 build time: reported (no line), real set + 100k + 1M.
S8 bottleneck: say from MEASURED night2/b BUILD timings (and my own scan timings) whether storage or compute is the limit at 12k/100k/1M. Extrapolations are labelled as extrapolations.
Controls: (a) brute force is written separately on raw uint64 (not on store codes). (b) corruption test is also run on an UNPROTECTED copy (no checksum check) to show flips would pass silently there (control for the test itself). (c) a query with a row not in any unit must return empty on both.
Any miss is written as FAIL with the number.
