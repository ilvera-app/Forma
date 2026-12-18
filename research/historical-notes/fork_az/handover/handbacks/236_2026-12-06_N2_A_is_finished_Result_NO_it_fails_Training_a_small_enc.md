time: 2026-12-06T02:42:42.354Z
source: agent-a5ecf1284bd595013.jsonl
(helper output, saved verbatim; not owner text)

N2-A is finished. Result: NO, it fails. Training a small encoder on behaviour twins did not help it find same-meaning functions in unseen libraries and concept groups.

**Kill signal (how many usable twin pairs)**
- 6,845 functions probed from 2,067 packages gave 16,535 automatic twin pairs; 1,940 functions have a twin.
- After holding out the test libraries and anything near a test concept, only **487 training pairs over 308 functions** remain. That passes the "enough data" line of 200 functions, but is very small.
- I read 40 random training pairs: 19 same meaning, 9 only related, 12 unrelated. The 80% label line **FAILS** (48%).

**Test** (183 questions, 45 hand-named groups, about 2,200 candidates; score = mean 1/rank, top 5)

| way | score | top 5 |
|---|---|---|
| ceiling: behaviour, my own extra mix (not the planned ceiling) | 0.435 | 68% |
| ceiling: behaviour, raw outputs | 0.346 | 55% |
| word overlap, code plus the helpers it calls | 0.341 | 44% |
| word overlap, own source | 0.329 | 43% |
| code graph without names, no training | 0.248 | 37% |
| our encoder, untrained | 0.242 | 36% |
| **our encoder, trained on twins** | **0.238** | 36% |
| trained on shuffled pairs | 0.232 | 34% |
| 4-word-chunk overlap (night1's text baseline) | 0.149 | 23% |

| pass line | difference (95% interval) | result |
|---|---|---|
| L1: beats all word baselines | vs chunks +0.088 (+0.030..+0.146); vs own words -0.092 (-0.177..-0.004); vs words plus helpers -0.103 (-0.175..-0.030) | **FAIL** |
| L2: beats shuffled pairs | +0.005 (-0.010..+0.021) | **FAIL** |
| L3: beats untrained | -0.004 (-0.021..+0.011) | **FAIL** |
| L4: beats no-training graph features | -0.011 (-0.038..+0.016) | **FAIL** |

**Why**
- The trainer works on its own training pairs (0.23 to 0.59; shuffled 0.20), but none of it carries over. It memorises.
- Three encoders were tried on validation: feature re-weighting 0.216 to 0.220, small neural bag 0.119 to 0.133, graph neural net 0.132 to 0.105. Only the first went to the test.
- My likely explanation, not proven: too few pairs, and about half of them are wrong or only related.

**Limits**
- The raw-behaviour ceiling is only about equal to word overlap on this pool.
- I made two rule changes (stricter twins; validation by twin clusters) after reading labels but before any encoder training or test number. Both are written in PASS_LINES.md.
- Closure-made wrappers were dropped everywhere, including 18 test members such as lodash camelCase, kebabCase and snakeCase.
- I removed 5 test members by hand before any model number, after reading only the start of each member's source. All hand checks are mine alone.

**Next (proposals, untested):** don't just train longer on these pairs. Get far more and cleaner pairs first, for example by confirming each twin on inputs made for that pair, or by making pairs with rewrites the prover shows keep behaviour.

**Safety**
- Packages were downloaded from the public npm registry with install scripts off.
- Third-party code ran only under `node --permission`: no writes or child processes, reads limited to the two package pools and the harness (one debug run also read my selftest folder), and a cleared environment.
- Network was blocked by my own hooks, not a full OS sandbox. A self-test showed write, child process, network, worker and outside reads blocked.
- Probing, the final data build, training and test ran at idle priority. Some short analysis and graph-building runs ran at normal priority, and the downloader and prober overlapped for a while.
- No money, GPU or other machines used; e2e, the Lean kernel and Ilvera OS were not touched. A final process check showed none of my processes running.
- I deleted only my own npm cache. `C:\Users\ilver\Desktop\AI\night2\a\pool` (about 5.3 GB) is kept for reruns and can be deleted. Disk C has about 111 GB free.

**Files**
- `C:\Users\ilver\Desktop\AI\night2\a\REPORT.md`
- `C:\Users\ilver\Desktop\AI\night2\a\PASS_LINES.md`
- `C:\Users\ilver\Desktop\AI\night2\a\test_result.txt`
- `C:\Users\ilver\Desktop\AI\night2\a\test_detail.txt`
- `C:\Users\ilver\Desktop\AI\night2\a\handcheck_pairs.txt`
- `C:\Users\ilver\Desktop\AI\night2\a\handcheck_judged.txt`
