# MODEL1 pass lines (written 2026-12-07, BEFORE any model result)

Question: does a frozen open code model add function knowledge that memory growth does not?
Setup: same 240 held-out targets, same 20 examples, same strict removals, same ~1,232 unseen inputs, same REBUILT rule
(>=99% of unseen inputs and >=95% of informative inputs) as night3/b (strict). The model sees ONLY the 20 examples
(and, in one arm, a one-line plain description). Never the name, never the library, never the source.
Every candidate runs under node --permission (no writes, no children, no network, time limit).
Memory baseline = night3/b res3.jsonl BUILD = 72/240 (30.0%) (FIND 64).
Models: Qwen2.5-Coder 0.5B, 1.5B, 7B (all Apache-2.0, base weights, GGUF on CPU).
How a model answer is scored:
 - POOL@k = any of k samples is REBUILT (oracle, the judge checks every candidate).
 - PICK@k = among k samples, only those that fit all 20 examples count; take the most common behaviour
   (ties: first); it must be REBUILT. This is what a real user could do (no secret test inputs).
 - CLEAN = success not flagged by the contamination check (below). Only CLEAN counts for pass lines.
Contamination check (per success, and per model with a memorisation probe):
 - candidate vs target source: normalised token 4-gram overlap (candidate grams found in target) >= 0.6, or
   identical long string/regex literal (>=12 chars) from the target source => FLAGGED (copy of library code).
 - probe: give the model the first 40% of the target source, greedy 120 tokens; if the continuation matches the real
   next tokens >= 70% => model KNOWS this library function (memorised target); a success on such a target is FLAGGED.
 - hand check of every model-only success.
Controls:
 - C1 shuffled: example outputs permuted between examples => model success must fall to <= 25% of the real-example count.
 - C2 random guess: 32 random memory functions per target (same removals) judged the same way; and the model with NO examples.
   Real model PICK@k must beat both by >= 3x or the model adds nothing.
Pass lines (primary: the best model at k=32 within the CPU budget; all numbers reported for every model/k):
 - M1: union(memory BUILD, model) CLEAN rebuilds >= 72 + 6 = 78 (+2.5 points).
 - M2: model-only CLEAN solves (model rebuilt, BUILD not) >= 6 and >= 70% of them real after hand check.
 - M3: C1 shuffled <= 25% of real, and model >= 3x random-guess (C2).
 - M4: gain per CPU-hour of the model (clean extra targets / CPU-hour) is reported next to memory growth (night3 growth: last doubling +2.7 points).
 All of M1-M3 needed for "weights help". If contamination removes the gain: say so, "weights help only by memorised library code" = NOT a pass.
Early kill: after 0.5B on the first 40 targets at k=8 (also 1.5B): if fit-all-examples candidates are 0, stop that model.
Parts (b) pieces-to-memory and (c) embeddings: reported as extra, cannot rescue a failed M1-M3.
 (c) pass line: embedding same-meaning retrieval beats raw behaviour (0.346/0.584) by >= 0.05 on both numbers, else FAIL.
