time: 2026-12-07T23:07:49.375Z
source: agent-ac9df3ace29f80e65.jsonl
(helper output, saved verbatim; not owner text)

# MODEL1 report: do frozen code-model weights add function knowledge? (2026-12-07/08)
(Write refused REPORT.md, so this is the full report. Pass lines are in fork_az/guided/model1/PASS_LINES.md, written before any result.)

## Short answer
NO, not shown. The test is SMALL because the CPU is too slow for the full 240 targets.
- M1 (union with memory >= memory alone + 6 targets): FAIL. Gain was 0.
- M2 (>= 6 clean model-only solves): FAIL. There were 0.
- M3 (shuffle collapse, 3x over random): not met (see Controls).
- (c) embeddings: not run.

## What I ran
- Same 240 held-out targets, 20 examples, unseen inputs and REBUILT rule as night3/b strict. Every candidate was judged under node --permission.
- The model sees only the 20 examples. There is no per-target description, so the description arm was not run.
- Models: Qwen2.5-Coder base 0.5B (Q8), 1.5B (Q8) and 7B (Q4_K_M). All Apache-2.0, GGUF on CPU with llama.cpp b13053. DeepSeek and StarCoder were not tried.
- Scale actually run, because the shared CPU gave about 4 tokens/s at Idle priority:
  - 0.5B, k=8, first 20 targets.
  - 1.5B, k=8, first 10 targets.
  - 7B, k=4, first 10 targets.
  - k=32 was not run.

## Numbers (rebuilt targets)
| | first 10 | 20 |
|---|---|---|
| memory BUILD | 5 | 9 |
| memory FIND | 4 | 8 |
| 0.5B | 1 | 1 |
| 1.5B | 2 | not run |
| 7B | 2 | not run |
| random 32 memory pieces | not computed | 2 |

- Random 32 memory pieces on all 240 solve 3 targets. At k=8 they solve 0.
- Picking one answer by the examples gave the same counts as "any sample is right".
- Greedy first sample alone: 0 for 0.5B, 0 for 1.5B, 1 for 7B.
- Model-only solves (model rebuilt, memory BUILD did not): 0 at every model size. Union with memory equals memory alone.
- The targets the models solved:
  - ansicolors cyan (adds "\x1b[36m" before and "\x1b[39m" after).
  - lodash mapKeys, on a string input (char to char object).
  - Memory BUILD solves both.
- Most targets were far off. The 0.5B fit all 20 examples on only 2 of 20 targets. It often wrote loops, "IMPLEMENT ME" or console.log.

## Controls
- NO examples: 0 solves (0.5B and 1.5B, on the solvable targets).
- SHUFFLED outputs: 0.5B 0 of 1. 1.5B still solved mapKeys (1 of 2). The shuffle did not collapse the model there, because the wrong outputs still show the same pattern and the model has the prior. This control is only partly met, with n=3.
- Random guess: see the table above (3 of 240 at k=32). The model sample is too tiny to prove "3x over random".

## Contamination
- Candidate vs real source (token 4-gram overlap and shared long literals): all 3 solved candidates are CLEAN. Overlap was 0.0 to 0.29 and no literals were shared.
- Memorisation probe (0.5B, first 40% of the real source plus package name, greedy, 10 targets): match with the real next code was 0.0 to 0.4. The exception is upperCaseFirst at 1.0, a trivial one-liner. The 1.5B and 7B were not probed.
- Contamination is about 0 here, but there was also nothing to discount.

## Cost on this CPU (shared, Idle priority)
| | CPU-s per target | solves | gain per CPU-hour |
|---|---|---|---|
| 0.5B (k=8) | 164 | 1 | about 1.1 |
| 1.5B (k=8) | 353 | 2 in 3,527 CPU-s | about 1 |
| 7B (k=4) | 566 | 2 in 5,658 CPU-s | about 0.4 |
| memory BUILD | about 17 | 72 in about 4,100 CPU-s | about 63 |

- The 0.5B costs about 0.3 CPU-s per generated token. The 7B ran about 0.6 tokens/s per stream.
- New knowledge per CPU-hour from the model is 0, because no target is model-only.
- The llama-cpp-python pip wheel crashed on this CPU (illegal instruction). The official llama.cpp zip works. Sharing the prompt across samples needed slot save/restore.

## Not done
- Full 240 targets, k=32, DeepSeek/StarCoder, the description arm.
- (b) model as glue guesser for memory search. Only the union view above was done, with no gain.
- (c) embeddings vs raw behaviour 0.346/0.584 on night2/a.
- With 10 to 20 targets I cannot exclude a small gain on the full set. But 0 model-only solves in 20/10/10 targets, where memory finds 25 to 50%, says the model is not a big new source.

## Verdict (one line)
On a small sample the frozen model solved only what memory already solves, with no copied code, at roughly 30 to 60 times the CPU cost: weights did NOT help here.

## 3 next ideas (proposals, untested)
1. Run 1.5B k=8 on only the targets memory misses (about 168), with all CPU free. That is the only place a gain can show.
2. Use the model only as a tie-breaker among memory pieces that fit all 20 examples (about 28 targets in the night3 gap analysis).
3. Ask the model for a tiny text edit after the nearest memory piece, with that piece shown, not for whole functions.

## Drop this line if
A full run on the memory-miss targets gives 0 clean model-only solves at 1.5B k=32.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\model1\)
- Scripts: PASS_LINES.md, truth.js, mk_truth.py, judge.js, judge.py, run_gen.py, srv.py, analyze.py, contam.py, probe.py, randbase.py.
- Data: truth.json, gen_*.jsonl, judged_*.json, probe_q05.jsonl, randbase.json.
- Kept: gguf/q05.gguf (0.5 GB) and llama_bin/.
- Deleted: 1.5B and 7B GGUF files and the pip wheel. Disk free is 96 GB. All my processes are stopped.
- 4 targets (333, 381, 390, 435) behave differently when run alone (state or cwd dependent). They were not special-cased.
- The project rules were kept: Idle priority, no changes to e2e/, pv4/, night*/ or the Lean kernel, Ilvera OS not touched, no personal data sent.
