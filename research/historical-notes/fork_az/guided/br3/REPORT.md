# BR3: a frozen model as translator (words -> examples), judged by exact code (2026-12-08). Short, plain words.

## One-line verdict
NO. A frozen 1.5B code model, used only as a translator from the doc sentence, does NOT close the gap. On 40 targets (31 with a correct piece in memory) it reaches 5.0% success (ungated), which is name-words level (DOC 2.5%, NAME 0.0%), far below real human examples (30%) and 3 simulated answers (27%). Under the gate it commits wrongly 27.5% of the time and is right 0%. Every main pass line FAILS. The built module works (interface, CLI, batch evaluator), and shows where the loss is.

## What was run (pass lines: PASS_LINES.md, written before results; amendments listed there, all made before any result)
- Targets: BR1 loop targets that have a doc sentence (JSDoc description first, else package description; code, arrows and "=>" lines removed): 54 found, 40 run (all 31 whose correct piece exists in the strictly cleaned memory + 9 others). Controls (name only, name deleted): 16 of the 31.
- Model: Qwen2.5-Coder-1.5B-Instruct (Q4, official Qwen GGUF, 1.1 GB), llama.cpp CPU, k=3 samples, temperature 0.5, 10 examples + 3 axes per sample, compact JSON (truncated JSON salvaged). 3B and 7B NOT run (CPU shared with other jobs: about 3 tokens/s per sample).
- Exact side: original function run in the node sandbox (no writes, no child processes, cleared env, no network); all 12,395 stored pieces run on every claimed input (validated: identical to BR1 columns on 2 test inputs); strict library removal + copy removal (Jaccard > 0.3); BR1 judge; battery tie-break; same engine for every arm. 3 seeds for random parts. Intervals: bootstrap over libraries (wide: 40 targets).
- 84 of 12,395 pieces (0.7%) did not run on the second batch of inputs (slow or crash); they never match.

## 1. Claim accuracy (original function as judge)
| set | claims | correct | note |
|---|---|---|---|
| all parsed claims, doc wish, 40 targets | 888 | 40.3% | many are null->null or trivial |
| kept after consistency vote | 97 (2.4 per target) | 45.4% | B1 line 80% FAIL (raw line 60% FAIL) |
| doc wish, same 16 controls targets: raw / kept | 371 / 45 | 43.9% / 53.3% | |
| name only (doc deleted), 16 targets: raw / kept | 262 / 40 | 16.0% / 20.0% | doc matters |
| name words deleted (leak), 16 targets: raw / kept | 310 / 34 | 26.1% / 41.2% | the name carries part of it |
Kept claims correct by input type: string 21/38, number 6/18, bool 3/4, object 5/5, null 0/6, "throws" claims 7/23. Targets whose kept claims are ALL correct: 7 of 33 that kept any.
The consistency filter barely raises accuracy (40% to 45%) and throws away much that was right: of the discarded claims the original confirms 252 (single-sample 242 of 582 = 42% were right).

## 2. What was discarded (no unverified claim feeds the search)
Of 888 parsed claims: 97 kept (10.9%), 582 single-sample (65.5%), 97 disagreeing (10.9%); plus 246 malformed or duplicate items and 9 unparseable answers dropped before. Only 16 of 40 targets keep 3 or more items (gate needs 3); 7 keep none.

## 3. End to end (same engine for all arms; 40 targets; success = picked piece correct on the wide judge; "gated" = commit only if >= 3 items and the piece fits all)
| arm | success, no gate [95% over libraries] | committed | gated success | wrong commit |
|---|---|---|---|---|
| NAME (name words only) | 0.0 [0,0] | - | - | - |
| DOC (doc words, no examples) | 2.5 [0,8.1] | - | - | - |
| SIM3 (3 simulated answers) | 26.7 [15.0,40.7] | 98% | 26.7 | 71.7% |
| SIM20 (20 simulated) | 47.5 [33.3,62.4] | 91% | 47.5 | 43.3% |
| REAL3 (3 real tests) | 30.8 [17.6,44.2] | 53% | 16.7 | 35.8% |
| REALALL (all real tests) | 30.0 [15.4,44.2] | 38% | 15.0 | 22.5% |
| M_DOC (model examples, voted) | 5.0 [0,12.8] | 27.5% | 0.0 | 27.5% |
| M_RAW (no vote) | 5.0 [0,12.8] | 17.5% | 0.0 | 17.5% |
| M_ORACLE (voted claims, wrong ones removed by the original; upper bound, not deployable) | 5.0 | 17.5% | 2.5 | 15.0 |
| M_RAWORACLE (ALL claims the original confirms, 7.3 per target; upper bound) | 15.0 [4.7,27.8] | 67.5% | 15.0 | 52.5 |
| M_DOC + SIM3 | 24.2 | 68% | 15.0 | 53.3 |
| M_DOC + REAL3 | 30.0 | 41% | 15.0 | 25.8 |
Controls (16 targets for the last three; same targets as M_DOC for the paired numbers): M_SHUF (other target's examples) 1.7; M_RAND (random memory outputs on the model's inputs) 2.5, commits 4.2%; M_NAMEONLY 0.0; M_NOLABEL 0.0 vs DOC_nolabel 0.0. Paired differences: M_DOC - NAME +5.0 [0.0,+12.8]; M_DOC - DOC +2.5 [0.0,+8.3]; M_DOC - SIM3 -21.7 [-34.2,-10.6]; M_DOC - REAL3 -25.8 [-38.5,-13.5]; M_DOC - M_RAW 0.0 [-7.1,+7.5]. The 2 targets M_DOC gets right (parse-json, safe-stable-stringify) are JSON-like functions that DOC words nearly find alone.
Note: these 40 targets are easier than the BR1 set (57% have a correct piece vs 33%), so BR1's 12-15% "real human" level is 30% here (ungated). All arms use the same targets.

## 4. Pass lines
| line | result |
|---|---|
| B1 claim accuracy kept >= 80%, raw >= 60% | FAIL (45.4%, 40.3%) |
| B2 M_DOC - NAME >= +6 with lower bound > 0, and M_DOC >= 12% | FAIL (+5.0 [0.0,12.8]; 5.0%) |
| B3 M_DOC - DOC >= +4, lower bound > 0 | FAIL (+2.5 [0.0,8.3]) |
| B4 controls (SHUF <= DOC + 25% gain, RAND <= DOC + 2, NAMEONLY <= M_DOC - 3) | formally met, NOT informative (the main arm is already near zero) |
| B5 leak: nolabel within 3 points of M_DOC | FAIL (0.0 vs 12.5 on the 16 targets; 2 of 16 targets), tiny sample |
| B6 wrong commits <= 5% with success >= 8% | FAIL (27.5% wrong, 0% right) |
| B7 contamination: model claims copying real tests; memorisation probe | claimed (input, output) pairs found in the target's real tests/README: 2.1% (inputs 5.3%); probe: 0 of 10 targets "known" (best token match 0.60 braces, line 0.70). No contamination effect visible, but there is almost no success to contaminate. |
| B8 cost | see section 6 |
| MOD1/MOD2/MOD3 module interface, CLI, batch evaluator | YES (section 7) |

## 5. Does a frozen translator close the gap?
No, with this model and this sample. Name only 0-2.5%, translator 5.0%, real human tests 30%, simulated answers 27-47%. The gap is not closed (a rise of 2.5 to 5 points is inside the bounds).
Where it fails (measured, not guessed):
1. Accuracy: 40-45% of claims right; a 1.5B model does not know what e.g. "braces" or "yaml" really output. Trivial claims (null -> null) are the easiest.
2. Yield: after voting only 2.4 items per target (10.9% of claims); the samples rarely repeat the same input. The oracle that keeps ALL correct claims (7.3 per target) reaches 15%, which is real-test level, but needs the original, so it cannot be used when the function is unknown.
3. Verification without the original: voting across 3 samples does not separate right from wrong (45% vs 40%). The cheap exact checks (types, shape, determinism of data) cannot find a wrong string output.
4. False friends: when 3+ items are kept the picked piece fits all of them for 69% of those targets but is right for 6% of them: few items from a weak translator leave many look-alikes.
5. The name helps the model (26% vs 44% claim accuracy when the name words are deleted) and the doc helps (16% name only vs 44%).
A bigger model (3B, 7B) was NOT tested; I do not know if it changes this. Proposal only: 3B/7B + more samples, same module (about 4 times the CPU).
Honesty: public libraries are in the model's training data; this test is on public npm code the model may have seen, so even a pass would only show "works on seen code". Also: the 40 targets, 3 seeds, one model, one prompt; intervals are wide.

## 6. CPU cost per wish
- Model: about 280 CPU-seconds per wish (3 samples x 300 tokens, 1.5B), 110-190 s wall on this shared machine (6 threads/4 threads).
- Exact side: the original check is about 5 s. Running the whole memory (12,395 pieces) on new inputs has a large fixed cost: about 15 minutes wall on 3 workers even for 1-50 new inputs (903 s for 51 inputs; 6,055 s wall for 422 inputs while other jobs ran). Results are cached per input. A wish costs about 15 min of memory scan unless its inputs are already cached. This is the real cost, not the model.

## 7. The built module (owner asked: build the translator)
Folder fork_az/guided/br3/translator/ (README.md documents the interface):
- translate(wish, context) -> Intent: cube (input -> expected / throws, confidence, votes, status, provenance, checks), laws (only tested ones), brief (job + axes), discarded claims with reasons, meta (counts, accuracy in train mode); `weight`, `tags`, `extra` fields so a later learning judge can learn focus (taste) over many exact axes.
- Modes: train (original run on every claim: claim accuracy, optional oracle arm) and deploy (consistency, shape, determinism, memory agreement only).
- Front end for the SYS2 machinery (pipeline.py + core/ copy of the engine and world loader; memory read-only): find among memory, battery tie-break, gate, explanation. CLI: `python -m translator.run --wish "..." --name x --find` (tested on one wish: runs end to end, answered "I do not know: 1 claim kept"). Batch: `python -m translator.evaluate all` then `python -m translator.arms` (out/tables.md, out/arms.json).
- Limits: one-argument functions, JSON-value inputs; in deploy mode memory includes the library of the wish (no removal), laws are only checked on the cube itself and not yet used for matching; the memory-agreement feature is computed but not used for filtering.

## Files
br3/PASS_LINES.md, targets3.py/json, gen3.py, gen_q15i_{doc,nameonly,nolabel}_k3.jsonl (raw model answers), acc3.py, contam3.py, probe3.py + out_probe.json, subset_*.json, ceiling_t.json, out/ (intents, arms.json, tables.md), translator/, log_*.txt.
