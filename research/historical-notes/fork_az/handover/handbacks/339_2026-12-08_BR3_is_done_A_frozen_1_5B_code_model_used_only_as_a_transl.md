time: 2026-12-08T22:45:00.481Z
source: agent-af106c8a203fd42b8.jsonl
(helper output, saved verbatim; not owner text)

BR3 is done. A frozen 1.5B code model, used only as a translator from the doc sentence, does not close the gap. Every main pass line fails. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\br3\REPORT.md. MASTER.md has a milestone line appended at the end of the file.

**Setup**
- Pass lines were written before any result, in br3/PASS_LINES.md. Two compute-driven amendments were also made before results.
- Model: Qwen2.5-Coder-1.5B-Instruct Q4 (1.1 GB, official Qwen GGUF), llama.cpp, k=3 samples, 10 examples plus 3 axes per sample. 3B and 7B were not run: the CPU was shared with other jobs (about 3 tokens/s per sample).
- Targets: 40 BR1 targets that have a doc sentence (doc text has no examples, code or arrows), of which 31 have a correct piece in the strictly cleaned memory. Controls run on 16 of those 31.
- Same engine for every arm: strict library removal plus copy removal, BR1 judge, battery tie-break, 3 seeds. Intervals are bootstrap over libraries, and they are wide.
- These 40 targets are easier than the BR1 set (57% have a correct piece, against 33%). Real human tests give 30% here, against 12-15% in BR1. Compare arms only within this table.

**Claim accuracy (the original function runs on the model's inputs)**
- Raw: 40.3% of 888 claims are correct. Kept after the vote: 45.4% of 97. The line was 80% and 60%, so B1 fails.
- Only 10.9% of claims survive the vote, about 2.4 per target.
- The vote throws away good claims. Of the 582 single-sample discards, 242 (42%) were correct.
- Claim accuracy with the doc is 43.9%. With name only it is 16.0%. With name words deleted it is 26.1%.

**End to end (success, no gate)**

| arm | success | note |
|---|---|---|
| NAME | 0.0 | |
| DOC (doc words, no examples) | 2.5 | |
| M_DOC (model examples, voted) | 5.0 [0, 12.8] | |
| 3 simulated answers | 26.7 | |
| 20 simulated answers | 47.5 | |
| 3 real tests | 30.8 | |
| all real tests | 30.0 | |
| model claims plus 3 real tests | 30.0 | |
| model claims plus 3 simulated | 24.2 | no gain over the baseline alone |

- M_DOC minus DOC is +2.5 [0, +8.3]. M_DOC minus 3 simulated answers is -21.7 [-34.2, -10.6].
- Gated, M_DOC is right 0% of the time and commits wrongly 27.5% of the time.
- Controls: shuffled examples 1.7, random outputs 2.5, name only 0.0, name deleted 0.0. They are formally met but not informative, because the main arm is already near zero.
- The 2 targets M_DOC gets right are JSON-like functions that doc words nearly find alone.
- Upper bound: if the original function keeps all the correct claims (7.3 per target), success is 15%, about real-test level. That cannot be used when the original is unknown.

**Pass lines**

| line | result |
|---|---|
| B1 claim accuracy | FAIL |
| B2 gap closing | FAIL (+5.0 [0, 12.8]; 5.0% against the 12% line) |
| B3 translator matters | FAIL |
| B4 controls | formally met, not informative |
| B5 leak (name words deleted) | FAIL (0.0 against 12.5 on 16 targets, tiny sample) |
| B6 wrong commits | FAIL |
| B7 contamination | no contamination effect visible, but there is almost no success to contaminate |

- B7 detail: 2.1% of claimed input/output pairs are found in the target's real tests or README. The memorisation probe found 0 of 10 targets "known" (best token match 0.60, line 0.70).

**Where it fails**
- Low claim accuracy.
- Low yield: samples rarely repeat the same input, so voting leaves few items.
- The vote cannot separate right from wrong claims (45% against 40%), and the cheap exact checks cannot find a wrong string output.
- Few items leave many look-alike pieces. When 3 or more items are kept, the picked piece fits all of them for 69% of those targets but is right for only 6%.

**CPU cost per wish**
- Model: about 280 CPU-seconds, 110-190 s wall on the shared machine.
- Original check: about 5 s.
- Running all 12,395 stored pieces on new inputs has a large fixed cost: about 15 minutes wall on 3 workers even for 1 to 50 new inputs. Results are cached per input.
- 84 of 12,395 pieces (0.7%) did not run on the second input batch and never match.

**Contamination caveat:** the libraries are public npm code the model may have seen, so even a pass would only mean "works on seen code".

**The module (built at the owner's request)**
It is in fork_az/guided/br3/translator/. The interface is documented in translator/README.md.
- `translate(wish, context)` returns an Intent with the cube, tested laws, a brief, confidence and provenance, and discarded claims with reasons.
- Cube items carry `weight`, `tags` and `extra` fields, so a later learning judge can learn focus over exact axes.
- Two modes. Train mode runs the original on every claim and measures accuracy. Deploy mode uses consistency, shape, determinism and memory agreement only.
- pipeline.py wires the cube into the SYS2 machinery (find in memory, battery tie-break, gate, explanation). The memory data is read-only. Under core/ there is a copy of the BR1/SYS2 engine and world loader, not a copy of system2 itself.
- `python -m translator.run --wish "..." --name x --find` ran end to end on one wish and answered "I do not know" (1 claim kept).
- Batch evaluator: `python -m translator.evaluate all`, then `python -m translator.arms`. Tables are in br3/out/tables.md.
- Limits: one-argument functions only, and JSON-value inputs. In deploy mode the memory still includes the wish's own library. Laws are checked only on the cube and are not yet used for matching. Memory agreement is computed but not used for filtering.

**Proposal, untested**
Try 3B or 7B with more samples through the same module, at roughly 4 times the CPU. I do not know whether that changes the result.

**Cleanup**
No processes of mine are left running. A stale `find /` I had started is stopped. The 1.1 GB model is in br3/gguf/. I did not change e2e/, pv4/, night*/, system*/, g2/, model1/, br1/, Ilvera OS or the Lean kernel; the model1 llama.cpp binary was only read.
