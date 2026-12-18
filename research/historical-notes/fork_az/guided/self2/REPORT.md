# SELF2 REPORT (2026-12-08). Plain words. Pass lines: PASS_LINES.md (written before numbers; two amendments, each written before the numbers it covers).

## One line
The round loop and all measures work and are resumable. Growth is only from OUTSIDE knowledge: log-linear (+7.2 points T1 per doubling of memory), bending, NOT exponential. Self-made knowledge (macros) adds nothing measurable (about 1 verified macro per round in ~150 tries), and learning speed FALLS, not rises. No mechanism compounds.

## What was built (fork_az/guided/self2/)
- s2.py: round loop. Round r = (1) ingest 800 outside pieces (AID), (2) self-generate: verified case-split compositions f(x) if class(x) else g(x) of arena members (400 never-evaluated reservoir pieces), (3) learn: picker twin+vote (grow1) [learn1 model not used], (4) practise: strict T1/T2 (240 targets each, grow1 harness, strict removal), (5) prove: audit on probe columns never used for acceptance, (6) ratchet. Checkpointed per arm (state_*.pkl), resumable, ~1-3 min per arm per round on stored outputs (well under 25 min). Logs: rounds*.jsonl, rounds*.md (tables per arm), MORNING.md, FINAL_ANALYSIS.md, fits*.json.
- analyze.py / analyze2.py: tables, paired bootstrap over libraries, fits, learning speed, second derivative. m4.py: learned picker.
- Runs: v1 strict ratchet (rounds.jsonl), v1 no ratchet (rounds_norat.jsonl), v2 no ratchet + confirm tier, seed 1 (rounds_norat_v2.jsonl), seeds 2 and 3 (C0, F, CR), M4 (rounds_m4.jsonl). 12 rounds each, memory 600 -> 10,200 outside pieces.

## Pass lines and results (nothing rounded)
- S1 self-gen works (>=30 macros/round, hand check >=14 of 20 real): FAIL. 0 to 3 macros per round (about 0.7-1% of 150 tries; 12 / 7 / 15 macros over 12 rounds in seeds 1/2/3). Hand check of 16 macros I read: about 6 are blends of two near-copy functions of the same idea (slugify, kebabCase, toCamelCase), about 6 are spurious fits through junk pieces (e.g. semver:minor + a base64 helper for "decodedLength"; super:merge for "reverse"), 4 unclear. Not >=14/20.  (Cross-check: ARENA2 real node search got ~2.6% in round 1.)
- S2 beats same-size random control: FAIL. Final T1/T2 targets (of 240): F 85/22 vs CR 86/22 vs C0 85/22 (seed 1); 88/23 vs 88/23 (seed 2); 89/22 vs 90/22 (seed 3). Paired T1 difference F - CR = -0.4 [-1.3, 0.0].
- S3 aid falls: FAIL. Aid index (outside / (outside + self-made)) = 0.9997 and never moves. The same T1 level needs the same outside pieces with or without macros (T1>=30%: 4,800-5,400 pieces both).
- S4 audit upper bound <=1%: FAIL. Macros that pass the verify probes still fail the independent audit probes: v1 (one tier) 8 of 15 pass (47% wrong); v2 (extra confirm tier) 28 of 34 pass = 18% wrong, Wilson 95% [8%, 34%]. (Matches PROVE1: recorded probes alone miss ~30% of planted faults.) Outside pieces are real runs and were assumed right (not audited here).
- S5 mechanisms (bar: +1.0 point with interval above 0 vs named comparator), final round: M1 failure-driven targeted fetch vs random fetch: FAIL (round 8 -9.2 [-16.4,-2.2], round 12 +2.1 [0.0,+4.8]; it pulls junk near-twins of unsolved arena members early). M2 frontier curriculum vs random order: FAIL (+0.0; same macros). M3 compounding macros (macros as parts of macros): FAIL (0 depth-2 macros ever appeared). M4 false-friend learned picker (self-made tasks, logistic regression, shuffled-label control): FAIL (T1 +1.2 [-2.5,+5.1] vs twin+vote, +0.1 mean over last 4 rounds; vs shuffled +1.2 [-1.7,+3.9]). M5 dedupe+constant gate fetch vs random fetch: FAIL, HARMFUL (-11.2 [-16.7,-6.0]). M6 diversity fetch: FAIL (-2.5 [-5.9,+1.3]). Reading of M5/M6: targets live in popular behaviour classes; fetching "new" things or throwing away copies loses the twins that rebuild targets.
- S6 exponential: NOT supported (see fits).
- Strict ratchet as written (T1,T2 do not fall, regression loss <=3): FAILED AS A DESIGN. With false friends, adding 800 pieces typically gains 5-10 targets and loses 4-6; the rule would roll back 10 of 12 rounds even for plain outside-only data and froze the v1 loop at 32.5% from round 7. My noise floor of 3 was too low (I took it from grow1 which counted the whole 2.4k->12k step). Fixed rule not changed after the fact; the no-ratchet curve is the main one and the strict verdict is logged per round.

## Curve (outside knowledge only, no ratchet, mean of 3 seeds; T1 = strict 240 targets, T2 = other-repo 240)
| round | pieces | T1 % | T2 % |
|---|---|---|---|
| 1 | 1,400 | 17.4 | 3.3 |
| 2 | 2,200 | 20.4 | 4.3 |
| 3 | 3,000 | 22.2 | 5.4 |
| 4 | 3,800 | 25.8 | 5.7 |
| 5 | 4,600 | 28.2 | 6.2 |
| 6 | 5,400 | 29.9 | 6.7 |
| 7 | 6,200 | 31.7 | 7.8 |
| 8 | 7,000 | 33.2 | 7.8 |
| 9 | 7,800 | 34.0 | 8.2 |
| 10 | 8,600 | 35.0 | 8.6 |
| 11 | 9,400 | 35.8 | 8.5 |
| 12 | 10,200 | 36.4 | 9.3 |
Seed sd of T1 about 0.4-1.7 points, so gains smaller than ~2 points between single rounds are noise. Oracle (some piece rebuilds) at 10.2k: 43.3% T1; picker gets 35.4%: the gap (picking) is 8 points and widens with memory (pick accuracy 0.90 -> 0.74; false-friend rate among fits-all-20 stays ~0.33).

## Fits (seed-mean T1; AICc lower = better; holdout = error predicting last 2 rounds)
- vs round: saturating wins clearly (AICc -15.0, holdout error 0.55; ceiling ~41%, rate 0.15/round); linear +1.7/round (AICc 13.9, holdout 3.6); exponential collapses to linear (rate ~0): there is NO exponential part. Prediction 4 rounds on: saturating 38.8 [38.0, 39.5], linear 45.6.
- vs log2(pieces): linear fits best on holdout (0.14): +7.2 points per doubling (grow1 said +6-7). Exponential in log-size has a slightly lower AICc (-5.3 vs -4.1) but holdout error 1.27 and an absurd forecast (84% in 4 rounds): rejected. Saturating in log-size equals linear (not separable with 12 points).
- Plain verdict: log-linear in memory size, concave in rounds, heading to the single-piece ceiling (45.8% T1 / 14.6% T2). To go on at +7 per doubling needs about 2x the pieces per +7 points.

## Intelligence composite (fixed in PASS_LINES) and learning speed
- Composite = mean of [T1/45.8, T2/14.6, pick accuracy (T1,T2 mean), audit pass share]. Outside only (C0, v2): 0.636, 0.672, 0.707, 0.717, 0.737, 0.749, 0.787, 0.782, 0.775, 0.770, 0.780, 0.786 for rounds 1-12: rises, flattens at about 0.78 (pick accuracy falls while coverage rises). Components visible in rounds_norat_v2.md. NOT in the composite (not from this loop; STUB): same-meaning retrieval MRR on 183 questions (LEARN1 reports learned models 0.06-0.09 vs words 0.33 and raw 0.35), bug-pair separation, intent-loop questions (INTG1: ~11 flat, not falling with memory).
- Learning speed (T1 points per round, 3-seed mean): +3.1, +1.8, +3.6, +2.4, +1.7, +1.8, +1.5, +0.8, +1.0, +0.8, +0.6 (rounds 2-12). Per CPU-hour of evaluation: 980 -> 190 points/h. Per 1000 new pieces: 3.8 -> 0.7. Second derivative = -0.25 points/round^2, 95% [-0.38,-0.12]: learning speed FALLS (is not rising). Time to level: 20% at round 2, 25% round 4, 30% round 7 (6.2k pieces), 35% round 10 (8.6k), 40% not reached in 12 rounds. Each next 5 points costs more rounds than the last.
- Note: CPU numbers measure evaluation cost only (stored outputs); they do not include the original download/extract cost of the pieces, which is the real aid cost.

## Answers to the owner's questions
- Does the need for outside knowledge fall? No. Aid index 0.9997. Every point still comes from outside pieces.
- Which mechanism compounds? None. Macros: ~1 per round, and equal to adding nothing. Learned picker: no gain over twin+vote beyond noise. Compounding macros: never formed a second level.
- Where is the lever? PICKING (oracle 43.3 vs 35.4; K2 found the same) and more outside DOMAIN pieces. A real picker gain would be worth up to +8; both pickers I tried (twin+vote, learned) leave most of it.
- Is the self-check honest? Yes: audit columns were never used for acceptance and still exposed 18-47% bad macros. A stronger verifier (real execution on fresh inputs, PROVE1 tiers) is needed before any self-made item may enter. Not wired in (not landed as a callable layer).

## Stubs and limits (said plainly)
- Stored-output world only; chains/glue/real code execution not done; case-split compositions only (about 300 input classes). ALGO1 (boolean toy world), LEARN1 (learned model), PROVE1 (verifier), K1 farm, ARENA2 macros, K2, STORE1, INTG1 outputs were NOT plugged into the loop (formats differ, or not callable); only cited. Outside pieces are the existing 12.4k pool released 800 per round (a stand-in for the K1 farm; AID = pieces released).
- Strict ratchet was run only in v1; rolled-back rounds there waste that round's 800 pieces.
- My arena macros copy behaviour of reservoir pieces that outside aid never fetched; even so no gain.
- Seeds: 3 for C0/F/CR; one seed for M2, M3, M5, M6, M4. Interval = paired bootstrap over libraries.
- Every number comes from my scripts; hand check was my own reading of 16 macros.

## 3 next ideas (proposals, untested)
1. Close the picking gap: it is 8 points of 43. Train the picker on real near-twin sets with exact ground truth (arena had only ~70 informative tasks per round; get thousands from the pool by leaving each piece out in turn).
2. A real verifier tier (execute the composition fresh on new inputs) before macros enter; then rerun with real chains (node sandbox) not just case-splits.
3. Feed new DOMAIN knowledge (K1 python farm, 243 units so far, false friends noted) and measure the aid curve with real downloads, not a released pool.
Drop this line if: a picker trained on thousands of leave-one-out tasks still adds less than +2 T1 points at 12k.
