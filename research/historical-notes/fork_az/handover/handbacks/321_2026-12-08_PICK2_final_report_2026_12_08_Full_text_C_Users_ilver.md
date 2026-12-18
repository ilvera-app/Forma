time: 2026-12-08T03:23:23.180Z
source: agent-a72891037fae74784.jsonl
(helper output, saved verbatim; not owner text)

# PICK2 final report (2026-12-08). Full text: C:\Users\ilver\Desktop\AI\fork_az\guided\pick2\REPORT.md

## Verdict
The lookup does not work on fresh targets. The PICK1 lead was a leak, and I withdraw it. All pass lines FAIL. Do not build on the lookup.

## Most important finding: the PICK1 gain was a leak
- PICK1's store still held the label of the target being picked. Its "leave-library-out" filtered by the library of the picked piece, not the target's library, so it removed nothing.
- In all 11 improved picks (T1 and T2), the only reason for the change was "this exact piece was already marked bad for THIS target".
- I reproduced PICK1 exactly: T1 +3.33, T2 +1.25.
- With a real leave-library-out: T1 +0.42 and T2 0.0 (binary store). With the planned counting store: -0.4 and -0.5.
- Proof: dbg2.py and leak_check.txt in pick2/.
- So the "50% of the picker gap" was not lookup, not meaning, and not a copy effect.

## T3 and mechanism
- **T3:** 400 strict held-out targets from 327 libraries, none in T1 or T2.
  - Same selection rule as T2: at most 4 per library, strict removal.
  - I hand-checked 20 target sources. All are real small functions; 3 are odd but valid.
- **Store (fixed before running):** per piece, counts of VERIFIED-good and VERIFIED-bad picks from already-processed targets. Verified means the grow1 judge on held-out test inputs.
  - Rule: prefer good minus bad inside the twin+vote ties, then shortest.
  - Leave-library-out by library stem. Fixed random order, 50 orders, fed by the arm's own picks.
  - Sizes: all (12.3k pieces) and 5k (3 draws).
- **Room:** T3 twin+vote is 11.0 and the oracle is 14.25. The gap is only 3.25 points (13 of 400 targets), and only 34 targets are contested. A +2.0 gain would need 62% of that gap.

## Results (size all, points over twin+vote, 95% paired bootstrap over libraries)
| arm | T1 | T2 | T3 |
|---|---|---|---|
| LU (main) | -0.5 [-1.2,0.0] | -0.2 | -0.2 [-0.5,0.0] |
| good-only (no bad prior) | -0.2 | 0.0 | 0.0 |
| audited-only store | -0.3 | -0.2 | -0.2 |
| NC (exact piece, same-behaviour and source copies removed) | +0.1 | -0.1 | +0.1 [-0.5,+0.8] |
| shuffled labels | -0.2 | -0.2 | -0.1 |
| random pieces in store | +0.1 | 0.0 | 0.0 |
| popularity (ignore verification) | 0.0 | 0.0 | 0.0 |

- **Seeded T3:** pre-seeding the T3 store with T1+T2 verified picks gives -0.3 [-0.8,0.0].
- **Pooled run:** one store over all 880 targets gives T1 -0.2, T2 -0.2, T3 -0.3.
- **Offline pooled store (PICK1 style, honest):** 38.75 vs 39.17 on T1, 10.4 vs 10.8 on T2, 10.5 vs 11.0 on T3.
- **5k:** nothing is consistently above 0. T3 LU is -0.0, -0.1, -0.1 over the 3 draws.

## Online curve (compounding test)
- On T3 the slope is -0.5 [-1.4,0.0] points per full pass. The last third is lower than the first third (-0.4 vs -0.1).
- Accuracy by fifth, LU vs twin+vote: 11.0/11.1, 11.2/11.3, 11.0/11.1, 10.6/10.8, 10.2/10.7. It does not rise; it drifts slightly down.
- T1 slope is -1.2 [-2.9,0.0] and T2 slope is -0.6 [-1.8,0.0]. The seeded T3 slope is -0.2 [-1.2,+0.7]. No compounding.

## Pass lines
- P-A (T3 all, gain >= +2.0 with lower end above 0): FAIL, -0.2 [-0.5,0.0].
- P-B (curve rises): FAIL.
- P-C (copy-removed gain >= +1.0 with lower end above 0): FAIL, +0.1 [-0.5,+0.8].
- P-D (controls must not pass P-A): holds, but only because nothing passes.
- By the verdict rule written before running, P-A failing means no gain on fresh targets. It is not even a copy-lookup effect.

## Hand check
- Over 5 orders the lookup changed 429 unique (target, pick) pairs. The outcome changed in only 5 of them, all WORSE, and 0 were better.
- Of the 20 I read: 5 worse, 0 better, 15 both wrong. The 15 are targets with no real twin in memory, so the pick just moves among junk.

## Limits
- Stored outputs only; no code was run.
- The NC arm ran 10 orders; all other arms ran 50.
- Verified-solution replay adds no new pieces here, because a solved target's behaviour is already a piece. Only the confirmed-pick-count channel was tested.
- Compounding through new behaviours (BUILD or glue feeding memory) was NOT RUN.
- Embeddings and class-level keys were not tried.
- A first run of prep3.py wrote prep3.json and rel.npz into night2/b by a variable-name clash (HERE). I moved both to pick2 right away and fixed the script. Nothing else in night*/ changed.
- grow1, pick1, g2, e2e, pv4, prove1 and the Lean kernel are untouched. No processes are left running.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\pick2)
REPORT.md, PASS_LINES.md, prep3.py, enum3.py, online.py, analyze2.py, results_all.md, results_5k.md, dbg2.py, leak_check.txt, hand2.py, handcheck_raw.txt, NOTES.txt, plus data files (prep3.json, rel.npz, stats_T3.npz, sets3.pkl, res_all.pkl, res_5k.pkl, lvl.npy).

## Next ideas
1. Tell the owner the PICK1 lead is withdrawn. Make "score the arm with the target's own label deleted" a standing leak test.
2. Spend judge questions on contested targets: pick a question where the tied pieces disagree, and test it on T3.
3. Test compounding through new behaviours: BUILD/glue solves feeding memory at 5k on a fixed 60-target subset.
