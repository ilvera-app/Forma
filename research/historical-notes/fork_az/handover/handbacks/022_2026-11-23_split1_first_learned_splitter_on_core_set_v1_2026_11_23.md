time: 2026-11-23T01:09:32.013Z
source: agent-a6e1aaf68023fb005.jsonl
(helper output, saved verbatim; not owner text)

# split1: first learned splitter on core set v1 (2026-11-23)

## Summary (10 lines)
1. Built in toyworld/split1/: a tiny model (274k parameters, jax on CPU, 10 min of training) plus a top-down generator that uses core1's split rules and kernel checks. It reads core1 and data1 and edits neither.
2. The model alone, on held-out data1 test wishes: top-1 idea 82.5% on true tables and 80.8% on derived child wishes. Top-4 is 98.3% and 97.3%. L8 PASS.
3. Judged run v1, core1's 180 hidden programs: built 81.1%, right 80.6%, WRONG 0.6%, can't 18.9%. The enumerator (Q3) on the same programs: built 71.7%, wrong 0.6%, can't 28.3%.
4. v1 by size (3-5 / 6-8 / 9-12): can't 11.7 / 16.7 / 28.3% against the enumerator's 3.3 / 28.3 / 53.3%. The learned splitter is better on mid and big programs. It is worse on small ones by 8 points.
5. v1 on data1 test (sizes 26-40, 90 programs): built only 15.6%, wrong of built 1/14. This is far below the 50% line (L5 FAIL).
6. 0 own-wish failures in every run. Every split was kernel-checked.
7. Pass lines (written before the run, not changed): v1 PASS: L1, L3, L4, L6, L8, L9, L10. v1 FAIL: L2 (18.9% vs 14%), L5 (15.6% vs 50%), L7 (flat with size).
8. "Can't" is mostly my own 20 s time cap per rebuild round. On the 180 it was 28 of 34 can'ts. On test it was 53 of 76. Check counts were only about 100-400. So the generator is slow per check (bank building, look-ahead). It is not out of ideas.
9. Extra v2, run AFTER v1 was judged, one change only (BANKMATCH): a bank piece of up to 3-4 nodes that already meets the whole wish ends the branch. On the 180: can't 11.7% (L2 would pass), but wrong-of-built 1.3% = 2/159 (L3 would fail). On test: built 22.2%.
10. The learned part is the idea choice plus a size head used as look-ahead. Forward-only children and the siblings of binary ideas come from a hand-built bank, not from the model.

## What I built
- **enc.ts**: wish encoding. It takes the typed scope, the result type, and up to 16 rows. Only the last 4 columns of a longer wish are always seen: the first 12 rows plus the last 4, so new counter-examples stay visible.
  - Numbers: flags for finite, NaN, +/-Inf, -0, sign and integer, plus size (log10), tanh(v/4), fraction, odd, and 0.5. No bit patterns.
  - Strings: seen as UTF-16 units (length, first and last unit, surrogate, letter, digit, space-punctuation, non-ASCII flags, lone-surrogate flag).
  - Lists: length plus first and last element summaries, all-equal, sorted.
  - Records: field a and field b summaries.
  - Cell kind per row: exact / don't care / condition text / record with holes. Condition texts from core1 rules are parsed into a family plus an operand.
  - Relation features between the output and each of the last 4 scope variables: equal, lt/gt, difference, o=-x, o=2x, prefix, suffix, includes, length equal, and so on. These are hand features. Values themselves are encoded structurally.
  - Row size is 399 numbers.
- **dump.ts**: makes samples from data1 train shards. A = true table of every non-leaf, non-let node, labelled with its idea. B = the derived child wish (with don't-cares and conditions) of every exact or symbolic child that is not a leaf, labelled with the child's idea. 202k train samples. Test samples come from test shards 0-3 (4.7k).
- **model.ts, train.py**: row MLP (399→192→192), masked mean+max pool, MLP, then 31 idea logits plus 1 size output (log size). The class-weighted cross-entropy plus 0.2 times the size error is trained with Adam. The forward pass is re-implemented in TypeScript, so there is no process hand-off.
- **gen.ts**: the generator.
  - Leaves are checked first by exact match (var, literal, constant), and conditions are respected.
  - For non-leaf wishes, the model ranks ideas, masked by type feasibility, and tries the top ideas' moves up to k times per wish (k = 1, then 2, then 4). Alternatives are round-robin over ideas, with backtracking when a child fails.
  - Binary ideas (add sub mul div lt le eq and or cat lcat) and the other ideas with free parts (sat slice lget map filter if) take their siblings from a small bank of up to 3-4 node pieces. Pieces are deduplicated by their value table on the wish rows.
  - Candidates are ranked by look-ahead: the model's predicted size of each derived child wish, or 1 if a leaf already fits. At most 40 forward calls per idea.
  - The unary ideas (neg floor not slen llen get), plus rec and list, derive their children directly. cat/lcat also get a fixed split point (first or last k units).
  - mod, sindex and fold are forward-only. Their parts come from a bank search, checked forward.
  - `if` takes its condition from the bank. Both branches get the don't-care rows.
  - A path set stops cycles and no-progress moves.
  - Visible "can't" reasons: out of checks, out of time, no legal move, too deep (more than 20 levels).
  - Every derived child goes through core1 `composeCheck`. Nodes with two or more derived children use my own `checkJoint`, which takes witnesses for all of them at once. This is a generalisation of core1's check, not the original function.
- **run.ts**: the wish is a Q3-style table. It starts with 16 rows: 12 evenly spread from core1_fix `q1Edges` (edge values, program constants and neighbours) plus 4 random. Then up to 3 counter-examples per round are added from a pool of q1 edges plus 4,000 random, rebuilding until the pool agrees (max 10 rounds). The judge is core1_fix style: 2,000 fresh random inputs plus the independent edge set. The built program is also re-run on its own rows with evaluators A and B. The same procedure is used for set (a) and set (b).
- **summarize.ts**: tables, enumerator comparison read from core1_fix/results/final2 (the Q3 rows), and failure lists. **PASS_LINES.md**: written first, not changed.

## Results v1, the judged run (checks = kernel checks per program; ms per program, median / mean)

### (b) core1's 180 hidden programs, seed 2

| size | n | built | right | WRONG | can't | wrong of built | checks med/mean | ms med/mean |
|---|---|---|---|---|---|---|---|---|
| 3-5 | 60 | 88.3% | 88.3% | 0 | 11.7% | 0/53 | 2 / 63 | 90 / 2251 |
| 6-8 | 60 | 83.3% | 83.3% | 0 | 16.7% | 0/50 | 3 / 85 | 139 / 4339 |
| 9-12 | 60 | 71.7% | 70.0% | 1.7% | 28.3% | 1/43 | 9 / 131 | 315 / 6259 |
| ALL | 180 | 81.1% | 80.6% | 0.6% | 18.9% | 0.7% (1/146) | 3 / 93 | 154 / 4283 |
| enumerator Q3 | 180 | 71.7% | 71.1% | 0.6% | 28.3% | 0.8% (1/129) | cands med 35k | 1052 med |

Head to head: both built 112; only the enumerator built 17; only the learned splitter built 34.

### (a) data1 test, a deterministic 90 of the 653 programs (every 7th)

| size | n | built | right | WRONG | can't |
|---|---|---|---|---|---|
| 26-30 | 49 | 16.3% | 14.3% | 2.0% | 83.7% |
| 31-35 | 27 | 14.8% | 14.8% | 0 | 85.2% |
| 36-40 | 14 | 14.3% | 14.3% | 0 | 85.7% |
| ALL | 90 | 15.6% | 14.4% | 1.1% | 84.4% |

Wrong of built is 1/14. The built rate is flat with size, but at a low level. Checks are about 190 on average. Runs hit the time cap (mean ms 15.6k, median 20.2k).

### v2, post-hoc extra, same time cap

| set | built | right | WRONG | can't | wrong of built |
|---|---|---|---|---|---|
| 180 hidden | 88.3% | 87.2% | 1.1% | 11.7% | 1.3% (2/159) |
| 180 hidden, 3-5 | 96.7% | 96.7% | 0 | 3.3% | 0/58 |
| 180 hidden, 6-8 | 88.3% | 86.7% | 1.7% | 11.7% | 1/53 |
| 180 hidden, 9-12 | 80.0% | 78.3% | 1.7% | 20.0% | 1/48 |
| test (90) | 22.2% | 21.1% | 1.1% | 77.8% | 1/20 |

On the 180, median checks are 2 and median time 77 ms.

## Pass lines, as written, on v1
- L1 PASS: 0 own-wish failures, both sets.
- L2 FAIL: 18.9% can't against the 14% line. v2 11.7% would pass.
- L3 PASS: 0.7% wrong-of-built (line 1.0%). v2 1.3% would fail.
- L4 PASS: 0 wrong in small programs.
- L5 FAIL: 15.6% built against the 50% line. v2 22.2% still fails.
- L6 PASS nominally: 1/14, but the sample is tiny.
- L7 FAIL: big can't 28.3% against the 22.6% allowed. v2 20.0% against 9.95% still fails.
- L8 PASS: top-1 82.5%, top-4 98.3% (single label).
- L9 PASS: rows add up and every can't has a visible reason.
- L10 PASS: about 70 min total wall including 10 min training, at most 6 of my processes.

## Failures by hand
- **Wrong cases (v1/v2):**
  - `eq(sat(s,3), cat(s,s))` built as `lt(s," ")`. It differs only for text starting with a control character, e.g. "\u0000". This is the same hidden program and the same remaining wrong case as the enumerator Q3 (it is not in v1's list, only in v2's).
  - `{...}.b = cat(sat(s,n),"-")` built as `if(lt(s," "),"-",cat(...))`. The same control-character edge: the built program differs at "\u0000A".
  - On test, one long lcat of `[s]` pieces, wrong at the edge input "\u00000".
  - All are intent loss on rare inputs, not rule errors. The proposed fix from core1_fix (control-character edges) was not tried here.
- **Can't, 180 hidden (v1), by hidden root idea:** `?` (list or record literal roots, 68 programs, 7 can't), lget 4/13, map 4/15, eq 4/7, fold 2/3, lcat 2/19, sat 2/3, and singles in filter, sindex, or, slice, le, not, if, and, mod. Examples: `fold(l,false,(a,x)=>eq(0.5,x))`, `sindex(fold(...),"a")`, `lget(l,10,llen(l))`.
  - Forward-only parts that are not in the small bank (fold, sindex, mod, filter over a literal list) have no wish. They can only be found by bank search.
  - `lget(l,10,llen(l))` used all 1,500 checks before failing. I did not look into why.
- **Test (a):** 28 of 40 `lcat`-root and 19 of 20 `if`-root programs fail in v1 (v2: 24/40 and 19/20).
  - `if` needs a condition from the bank. Hidden conditions are often big folds.
  - `lcat` of two unknown big parts has no inverse. I only added a fixed split point.
  - Conditions (symbolic children, e.g. floor) get a witness value when concretised, which can destroy the shape. A trace on `floor(add(x,-1))` showed a long wrong descent in v1. v2's bank match fixes that case.
  - Depth reached 15 on average.
- **By child kind:** symbolic children (floor, lt, sat, slice) and forward-only children (fold, mod, sindex, map and filter list side) break most. Exact children (add, cat, rec, list, map body) mostly work.

## TESTED vs PROPOSAL
- TESTED: everything above, on these seeds and subsets: the model accuracy, the v1 and v2 runs, and the enumerator comparison (read from core1_fix results, not re-run).
- PROPOSAL, untested:
  - Bigger time cap. A 60 s run was started and killed unfinished, so there is no number.
  - A learned sibling scorer.
  - Wishes for forward-only parts (own conditions for sindex, mod, fold).
  - A split-point model for lcat.
  - Control-character edges.

## Limits
- Test set (a) is a 90-program subset, not all 653. v2 was not judged against pass lines and was written after v1 results were seen.
- Level-by-level is implemented as depth-first recursion with the same decisions (same result at k=1). All wishes of a level are not batched.
- `let` is never proposed (the enumerator also leaves it out). `lit`, `var` are leaves matched exactly, not model-chosen.
- Siblings and conditions come from a hand-built bank of up to 3-4 nodes. The model only ranks them through its size head, which was trained on true-sibling child wishes only, with no negatives. Its quality is not measured separately.
- Conditions are turned into one witness value for the next derivation. That is sound but stricter than needed.
- The wish rows can grow past 16 through counter-examples. The model sees only 16 of them.
- A timing caveat: other jobs shared the PC, and 20 s caps are wall-clock.
- Other possible bias: the hidden program's constants shape the Q3 edge rows. This is the same as core1_fix.

## Files (all under C:\Users\ilver\Desktop\AI\toyworld\split1\)
- PASS_LINES.md, enc.ts, dump.ts, train.py, model.ts, gen.ts, run.ts, summarize.ts, run_final.sh, run_v2.sh, model.json (5.7 MB, trained model), model_dev.json (an early 30 s model, unused in finals), feat/ (1.3 GB training features, can be deleted and rebuilt).
- results/: train.log, final_hid_*, final_test_* with summaries, v2_hid_* and v2_test_* with summaries, final_wall.txt.

## Re-run
- Features: `for s in train_0..15 test_0..3: node dump.ts <shard> feat/<shard>`.
- Training: `python train.py 10 192`. The path is %LOCALAPPDATA%\Programs\Python\Python312\python.exe.
- Judged v1: `sh run_final.sh`. Env MS=20000 BUDGET=1500 are the defaults used. It takes about 13 min with 6 processes.
- v2: `sh run_v2.sh`, which sets BANKMATCH=1.
- Summaries: `node summarize.ts final hid`, `node summarize.ts final test`, and the same with `v2`.
- One program trace: `TRACE=1 TIM=1 node run.ts hid dbg <shard> 180 60 2`.
