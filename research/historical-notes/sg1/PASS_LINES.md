# SG1 PASS LINES (written 2026-11-27 BEFORE any final run; not changed after seeing final numbers)

Question: does a reasoning core built by careful surgery from Qwen2.5-Coder-0.5B (layers 10..23 only; no embeddings, no LM head)
beat the SAME core from random init (and from scrambled weights), on a WIDE technical set it never saw, held out by SOURCE?

## Fixed set-up
- Wide set (sg1/build_wide.py, fixed seeds): 4 domains, thousands of graphs. Held-out unit = SOURCE:
  code = repo (data_night concepts, blur 7/4/1 = rounds 1/2/3), math = Mathlib module (3 parts), functions = library (real) / root operation (synthetic),
  reasoning = op skeleton. 4 folds by source (greedy balanced). A source is never in two folds.
- PRIMARY protocol: calibration + surgery + SVD basis + training use folds 0,1,2 ONLY. Test = fold 3, never touched before the final runs.
  If time allows a REPLICATION with the roles of the folds rotated (surgery redone on folds 1,2,3, test fold 0). A result counts as "shown" only if the primary test shows it; the replication is reported next to it.
- Arms (same data, steps, seeds, optimiser, size): TRANSPLANT, RANDOM init, SCRAMBLE (transplanted entries shuffled), MLP floor (no blocks).
  lr of blocks per arm chosen ONCE on an inner split of the train folds (train folds 0,1 / validate fold 2), never on the test fold.
- Metric: AUC per target (binary; macro one-vs-rest for class targets), accuracy next to majority-class accuracy for class targets.
  DOMAIN score = mean AUC over its targets (target list fixed in train.py TARGETS). Overall = mean of the 4 domain scores.
  SE = paired bootstrap over TEST SOURCES (2000 resamples), seeds averaged first. >= 3 seeds for the main sizes.
- Round curve: AUC after round 1, 2, 3 (code: blur 7 -> 4 -> 1).

## PASS lines
- G (gate; if it fails: "the core learns nothing here"): best arm has mean AUC > 0.60 in >= 3 of 4 domains.
- T1 (transplant value): TRANSPLANT beats RANDOM by > 2 SE on domain-mean AUC in >= 2 of 4 domains, and is not worse than RANDOM by > 1 SE in any domain.
- T2 (structure, not just scale): TRANSPLANT beats SCRAMBLE by > 1 SE on the overall mean.
- S (size): smallest core whose overall AUC >= 95% of the AUC of the largest core, for the TRANSPLANT arm. Reported as a number (no pass/fail); also the knowledge-check curve of the surgeon.
- R (sharpening): round 3 > round 1 by > 2 SE on the code domain mean AUC (the only domain with real blur levels). Other domains: reported only.
- D (data efficiency): TRANSPLANT trained on 50% of the train SOURCES >= RANDOM on 100% (difference > -1 SE of the overall mean).
- SURG (surgeon): the pruned donor keeps >= 95% of the unpruned knowledge-check score at <= 30% of the core-part parameters; every cut that hurt more than 0.015 AUC is restored (logged).
- INT (integration): the core runs over a real e2e concept graph and returns facts / types / next-skill scores in the e2e node format (smoke test, no number).

## Not shown / how failures are reported
- If T1 fails: "transplant does NOT beat random init on this wide set at this scale", with the numbers.
- If SCRAMBLE or MLP equal TRANSPLANT: any gain is not from the structure of the weights.
- A win in one domain or only on the replication is not a pass. Any line not measured is written NOT MEASURED.
- Numbers come from scripts that can be wrong: examples of items are looked at (sg1/out/examples.txt) before the numbers are believed.
