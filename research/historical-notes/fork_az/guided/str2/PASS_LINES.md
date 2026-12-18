# STR2 pass lines (written 2026-12-08 BEFORE any STR2 number)
Question: if the FORM of landscape programs is made real-code-shaped (behaviour-preserving scaffolds, real extractor graphs), do landscape-trained trace-first nets transfer to real code, positive and significant?
All gaps: paired bootstrap 95% over real families (real) or behaviours (exact world). Real eval data never trained on. Scaffold pieces come only from TRAIN-side real functions (night2/a split train set), never held-out families.
## F: form gap (step 1/2)
F1 report node count, depth, node-type histogram, shape distance (landscape vs real T1+ string-domain functions; unscaffolded vs scaffolded).
F2 "gap closed" = median node count of scaffolded within 25% of real AND node-label JS-divergence at least 50% lower than unscaffolded AND depth/shape (degree histogram) distance at least 50% lower.
F3 every scaffolded program equal to its core on the whole domain (1,381 strings) under BOTH evaluators (Python spec interpreter, node --permission): wrong count must be 0 (failures are dropped and counted, never stored).
## X: exact world sanity
X1 scaffolded-trained net on held-out behaviours (never in train): MRR must not drop more than 0.03 vs unscaffolded (on the same scaffolded test form).
## T: real transfer (a claim needs T1 AND (T2 or T3 or T4))
T1 zero-shot output features on the 725 real functions: best scaffolded trace arm gain over majority > 0 with CI above 0, AND beats unscaffolded, shuffled-labels and random-scaffold arms by >= +0.02 (CI above 0). Also output-only arm reported.
T2 183 questions: net vector beats untrained (CI above 0); fusion with raw (.346) >= +0.02 CI above 0, above fusion with shuffled/untrained; on top of raw+Qwen3: >= +0.01 CI above 0.
T3 real guesser (throws+identity), 3 seeds: pretrain + exec beats exec-only by >= +0.01 on both heads, CI above 0, in >= 2 of 3 seeds, and beats shuffled-labels pretrain.
T4 picker (T1 harness, twin+vote 39.2, shortest tie-break): net tie-break beats shortest by >= +1.0, CI above 0.
Verdict "closing the form gap makes real transfer positive and significant" = F2 and F3 and T1 and (T2 or T3 or T4). Otherwise no. No "partly".
