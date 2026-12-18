# Chapter 4 · From a request to a location in the current project

13 December 2026 · [Interactive comparison](replay.html) · [Frozen initial gates](protocol.md) · [First measurements](report.json) · [Previous history-only study](../README.md)

**Current source recovered files that history alone could not supply. Both first-study promotion gates failed.** The result is a ranked list of places to inspect. Neither reader has permission to edit, infer that a task is complete or silently drop a requirement.

**Follow-up.** The [two-stage reader](followup.md) passed a separate test on 800 requests across 53 repositories. [Explore the complete replay](focus.html). Use it to propose a starting point. The recent-history signal did not earn a default role, and multi-file coverage remains weak.

## First study

The reader sees a real issue, the tracked files at its designated base commit and up to 31 preceding changes along the first-parent chain. It does not get the target fix or regression tests. We score a hit if any of the suggested paths appears in the eventual solution diff. Hitting one file of a multi-file change counts. This measures file localization. It does not measure comprehension of all intentions, patch correctness or the performance of a complete SWE-bench agent.

| Reader | Python first | Python top five | Transfer first | Transfer top five |
|---|---:|---:|---:|---:|
| Path search | 62 | 134 | 34 | 73 |
| Current source BM25 | 110 | 250 | 44 | 100 |
| Recent history alone | 11 | 35 | 16 | 46 |
| Learned current source | 203 | 310 | 65 | 112 |
| Source and recent history | 197 | 307 | 68 | 115 |
| History assigned to wrong files | 198 | 309 | 69 | 118 |
| Also use earlier dated issue and test records | 203 | 317 | — | — |
| Requests | 500 | 500 | 202 | 202 |

The [500 prior Python requests](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) are exposed development records. A model trained on the other 11 repositories scored each project. On [SWE-bench Multilingual](https://huggingface.co/datasets/SWE-bench/SWE-bench_Multilingual), a single model fitted on the 12 Python projects transferred to 18 repositories with at least eight requests. This is a new task using these records. We did not run project code. No repository identifier entered the model.

- **New reach.** Of 156 requests for which earlier memories contained no correct file, 95 had a relevant top-five suggestion from source and 99 with recent history. These are counts on the original 156.
- **Simple comparator.** Learned source beat BM25 by 12.0 percentage points on Python, with a paired repository-resampled 95% interval of +7.7 to +18.4 points. The transfer difference was +5.9 points, interval −6.6 to +17.8. The evidence for a reliable cross-project advantage is weak.
- **No direct filename.** The [post-trial check](challenge.json) found a top-five hit on 206/367 Python and 80/155 transfer cases where the issue omitted every touched basename. This still allows clues such as identifiers and tracebacks.
- **History.** Moving history to the wrong files produced more hits than keeping it aligned on both cohorts. Do not treat the small transfer gain over source alone as evidence for recent memory. The older extension uses a 90-day date proxy from the preceding study, without a verified ancestry guarantee. It cannot be equated with the direct Git history signal.

## Inputs and audit trail

The [reader](source.py) gathered 2,241,657 file entries across the first 702 cases. It recomputed Git SHA-1 identifiers for 150,005 distinct blobs within projects, reading 2,785,449,508 bytes. Binary and over-512-KiB blobs retained path features only (9,229). All tracked regular files were eligible, including tests and documentation. No symlinks or submodules were followed. A shared per-project vocabulary is used to store counts efficiently. Only the current request's terms and its own snapshot's file statistics enter its ranking.

The [ranker](rank.py) uses a gradient-boosted tree model over paths, body term statistics and approximate declaration matches. Training negatives include high lexical matches and random files. The recent history signal uses prior commit subjects, recency, change size and frequency. The misaligned control rotates those signals by half the candidate list at scoring time. Numerical ranks were saved and hashed before the [grader](audit.py) loaded transfer solution fields. The [archive](current.sqlite) extends a copy of the preceding memory. Reopening it recovered 702 proposals. Benchmark labels appear only in the subsequent grading event.

Indexing consumed 444 summed worker-seconds across parallel tasks, with peak single-worker memory of 750 MiB. Training and scoring took 92 seconds. Reading a prepared index and ranking took 18.5 ms median and 70.5 ms p95, excluding Git transfer, indexing and training. The indexing memory peak exceeds the later chapter's 512 MiB target. No end-to-end speed claim follows.

## Reproduce

Run from this directory on Windows with Python, Git, psutil, NumPy, SciPy, scikit-learn and the parent study's DuckDB installation. The parent data and prior history predictions must exist. Use Python with assertions enabled and the -B flag. The scripts replace derived outputs. Git downloads can be substantial. No benchmark project is checked out or executed.

1. Run cohorts.py to fetch pinned pre-fix snapshots and their history. The [original acquisition helper](acquire.py) also supports fetching only the Python base commits.
2. Run source.py, rank.py, audit.py, challenge.py, persist.py and replay.py. The optional Node command `node check.cjs` exercises the replay controls without checking pixels.
3. Use lookup.py with an instance ID to reopen a saved suggestion and validate its paths and bytes against Git. The history and source score variants remain distinct. The visual replay covers this initial 702-case study.
