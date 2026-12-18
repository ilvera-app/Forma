time: 2026-11-29T13:13:48.483Z
source: agent-aabd3875806b9f4dc.jsonl
(helper output, saved verbatim; not owner text)

## BL1 result: FAIL. The learned part does not beat the simple heuristic.

On test, "pick the function with the most branches" (arm A) finds the fixed function first 41% of the time. The trained head on Qwen vectors (arm C) does it 10% of the time, which is about chance (11%).

### Data (frozen before training)
- Source is the 256 bd2 clean bugs. bd3 had no `bugs.jsonl` yet when I was ready, so nothing from bd3 was added.
- 7 bugs were dropped because their file had fewer than 2 functions. That leaves 249 location cases and 385 buggy/fixed pairs.
- Split is by repo hash (80/10/10):

| set | cases | repos | pairs |
|---|---|---|---|
| train | 144 | 21 | 236 |
| dev | 16 | 2 | 20 |
| test | 34 | 3 (filesize, picomatch, qs) | 46 |
| e2e_lib (separate) | 55 | 13 | 83 |
| gc4 e2e | 11 | 10 | none |

- **Overlap with the gc4 libraries:** 13 of the 20 libraries also had bd2 clean bugs (55 cases). I took them out of train and dev and scored them as the separate e2e_lib set.
- **gc4 e2e:** the 16 bugs sit in 18 functions across 11 files, so I made one case per file. Any buggy function in the top spot counts as a hit. These bugs are not fixed anywhere, so there is no pair task for them.
- **Token cap:** each function uses only its first 256 Qwen tokens. For pairs longer than 900 characters, both versions are cut at the same place, about 200 characters before the first difference (25 of the 46 test pairs).
- Qwen ran once over 3222 unique texts in about 109 minutes. It used about 2.5 GB of RAM, one process, Idle priority, 2 threads.

### Choices made on dev (16 cases, very noisy)
- A = most branches.
- B = higher mean log-p ranked first. This direction looks odd and probably just tracks length.
- C = logistic regression, C=0.01, vectors centred within each case.
- D = logistic regression, C=0.1.
- The best learned arm was C.

### Task L (bug location), test: 34 cases, about 18 functions per case

| arm | top-1 | SE | top-3 | SE |
|---|---|---|---|---|
| chance | 0.112 | 0.017 | 0.315 | 0.038 |
| A most branches | **0.412** | 0.086 | **0.685** | 0.080 |
| B surprise | 0.206 | 0.070 | 0.382 | 0.085 |
| C head on vectors | 0.100 | 0.050 | 0.471 | 0.087 |
| C-shuf (20 seeds) | 0.117 | 0.026 | 0.308 | 0.045 |
| D = C + surprise | 0.118 | 0.056 | 0.529 | 0.087 |

- C minus A on top-1: −0.312 ± 0.094.
- C minus C-shuf on top-1: −0.017 ± 0.061.
- **Pass line: FAIL.** Both conditions miss.
- On top-3, C beats C-shuf by +0.163 ± 0.069, which is over 2 SE. So there is a weak learned signal, but it is still below A.

### Task L on the extra sets

| set | A top-1 | B | C | C-shuf | D | chance |
|---|---|---|---|---|---|---|
| gc4 e2e (11) | 0.600 ± 0.148 | 0.273 | 0.364 ± 0.152 | 0.255 | 0.364 | 0.221 |
| e2e_lib (55) | 0.513 ± 0.065 | 0.400 | 0.327 ± 0.064 | 0.273 | 0.309 | 0.274 |

C does not beat A or C-shuf by more than 2 SE on either set.

### Task P (which of the two versions is buggy, chance 0.5)
- Test, 46 pairs: A (fewer branches = buggy) 0.685 ± 0.055, B 0.457, C 0.652 ± 0.071, C-shuf 0.492, D 0.652.
- C minus A: −0.033 ± 0.068. C minus C-shuf: +0.160 ± 0.073. **Pass line: FAIL.** C learned something real, but no more than A.
- e2e_lib, 83 pairs: A 0.693, C 0.687, C-shuf 0.540. Same picture.
- These SEs count each pair separately; pairs from the same commit were not grouped.

### Examples I checked (printed in `out/test_log.txt`)
- The ranks look right. On qs bugs, C often puts the fixed function first, for example `stringify` and `parseArrayValue`.
- On picomatch, C prefers the huge `parse` function (941 lines) over the small inner `parse>push` that was fixed. Nested outer functions contain their inner ones, which hurts this task.
- On percentile, C ranks the tiny error helpers first.
- What C mostly picks up is "big, central function", and the branch count does that better.

### Limits to keep in mind
- Test is only 3 repos, mostly qs.
- Dev is 2 repos and 16 cases, so the settings chosen on it are shaky.
- Code past the first 256 tokens of a function is not seen.

### Plain lesson
With about 150 training bugs, frozen Qwen block-8 vectors plus a small head do not locate bugs better than counting branches. They do carry a small real signal, since they beat shuffled labels on top-3 and on the pair task. A fair next try would need many more bugs (for example once bd3 finishes); that is a proposal, not tested.

### Files (all in `C:\Users\ilver\Desktop\AI\bl1\`)
- `PASS_LINES.md` (written before any test number)
- `build.py`, `split.js`, `embed.py`, `evalbl.py`
- `out\cases.json`, `out\pairs.json`, `out\texts.json`, `out\data_list.txt` (the frozen data list)
- `out\choices_dev.json`, `out\dev_log.txt`, `out\test_log.txt`
- `work\emb\*.npz` (vectors and surprise numbers)
