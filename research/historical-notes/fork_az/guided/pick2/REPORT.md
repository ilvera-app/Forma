# PICK2 report (2026-12-08). Short and plain.
Pass lines: PASS_LINES.md (written before any picker number). Tables: results_all.md, results_5k.md. Leak proof: leak_check.txt (script dbg2.py). Hand check: handcheck_raw.txt.

## Verdict in one line
The lookup does NOT work on fresh targets, and the PICK1 lead was a LEAK (my reading is proven by script, see below). Gain on T3 = -0.2 [-0.5,+0.0] points. All pass lines FAIL. Do not build on the lookup.

## What I found first (most important)
PICK1's "+3.3 [+1.2,+5.8]" used a store that still held the label of the target being picked. Its "leave-library-out" filtered by the library of the PICKED PIECE, not of the target, so it removed nothing. In all 11 improved T1/T2 picks the only reason for the change was: "this exact piece was already marked bad for THIS target". That is the answer key.
- I reproduced PICK1 exactly: T1 +3.33, T2 +1.25.
- With a real leave-library-out (target's own library out): T1 +0.42, T2 0.0 (binary store), and -0.4/-0.5 with the planned counting store.
- So the "50% of the picker gap" was not lookup, not meaning, and not a copy effect. It was leakage. PICK1's lead is withdrawn.

## What was built
- T3: 400 strict held-out targets, 327 libraries, 0 libraries shared with T1 or T2 (same selection rule as T2, max 4 per library, strict removal; mean 43.6 pieces removed per target). Hand check of 20 target sources: all real small functions; 3 are odd but valid (minified, a generic "enclose", a key builder). Not used for any tuning.
- Store (fixed before running): per piece, count of processed targets whose pick was this piece and was VERIFIED right (good) or wrong (bad) on the target's held-out unseen inputs; rule: inside the twin+vote ties prefer good minus bad, then shortest. Leave-library-out by target library stem. Online: random fixed order, store only from already processed targets, fed by the arm's own picks. 50 random orders (curve = mean). Sizes: all 12.3k (1 draw) and 5k (3 draws).
- Arms: twin+vote, random tie-break, LU (main), LU good-only (no bad prior), LU fed by twin+vote picks, LU without related targets, shuffled labels, random pieces in store, popularity (ignore verification), audited-only (PROVE1 T1/T2 pieces only), soft near-copy-removed similarity (NC; exact piece, same behaviour and source copies removed), T3 seeded with T1+T2 verified picks, pooled run over all 880 targets.

## Results (size all, points over twin+vote, 95% paired bootstrap over libraries)
Room first: T3 twin+vote 11.0, oracle 14.25: gap only 3.25 points (13 targets of 400). 34 contested targets. T1 39.2 / 45.8, T2 10.8 / 14.6. Random tie-break: T1 31.0, T2 7.7, T3 8.3.
| arm | T1 | T2 | T3 |
|---|---|---|---|
| LU (main, online own store) | -0.5 [-1.2,+0.0] | -0.2 [-0.7,+0.0] | -0.2 [-0.5,+0.0] |
| LU good only (no bad prior) | -0.2 | 0.0 | 0.0 |
| LU fed by twin+vote picks | -0.5 | -0.2 | -0.1 |
| LU without related targets | -0.5 | -0.2 | -0.2 |
| audited-only store | -0.3 | -0.2 | -0.2 [-0.5,+0.0] |
| NC (copies removed, soft) | +0.1 [-1.8,+1.9] | -0.1 | +0.1 [-0.5,+0.8] |
| shuffled labels | -0.2 | -0.2 | -0.1 |
| random pieces in store | +0.1 | 0.0 | 0.0 |
| popularity | 0.0 | 0.0 | 0.0 |
| T3 seeded with T1+T2 picks | | | -0.3 [-0.8,+0.0] |
| offline pooled store (PICK1 style, honest) | 38.75 vs 39.17 | 10.4 vs 10.8 | 10.5 vs 11.0 |
Pooled online run over all 880 targets: T1 -0.2, T2 -0.2, T3 -0.3 (all intervals include 0 or are slightly below). 5k (3 draws): all arms between -0.9 and +0.7, nothing consistently above 0; T3 LU -0.0, -0.1, -0.1.

## Online curve (the compounding test)
Gain per target vs fraction of targets processed, T3, 50 orders: slope -0.5 [-1.4,+0.0] points per full pass; first third -0.1, middle -0.2, last third -0.4; last minus first -0.3 [-0.9,+0.0]. Accuracy by fifth, LU / twin+vote: 11.0/11.1, 11.2/11.3, 11.0/11.1, 10.6/10.8, 10.2/10.7. It does not rise; it drifts slightly DOWN. T1 own store -1.2 [-2.9,+0.0], T2 -0.6 [-1.8,+0.0] (slope). Seeded T3: -0.2 [-1.2,+0.7]. No compounding seen.

## Pass lines (from PASS_LINES.md)
- P-A (T3 all, LU >= +2.0, lower end > 0): FAIL (-0.2 [-0.5,+0.0]).
- P-B (curve rises, last third > first third): FAIL (slope -0.5, last third lower than first).
- P-C (copy removed arm >= +1.0, lower > 0): FAIL (+0.1 [-0.5,+0.8]).
- P-D (controls must not pass P-A): holds, but only because nothing passes.
- Verdict rule: A fails = no gain on fresh targets. It is not even a copy-lookup effect.

## Hand check (20 changed picks, my reading, handcheck_raw.txt)
In 5 orders the lookup changed 429 unique (target, pick) pairs; the outcome changed in only 5 of them, all WORSE (old pick right, new pick wrong), 0 better. The 20 I read: 5 worse (e.g. `trim` replaced by a trim-plus-collapse-spaces cousin; `strict-uri-encode` replaced by `secure-filters:uri`), 0 better, 15 both wrong (targets with no real twin in memory; the pick just moves among junk like easing one-liners and js-yaml pass-through functions).

## Honest limits
- Stored outputs only; no code run. T3 has only 13 targets of room at full memory, so a +2.0 gain would be 62% of the gap; the test is hard to pass, but the point estimate is negative, not just small.
- "Verified" = the grow1 judge on the target's held-out test inputs (same as the ratchet judge).
- Near-copy arm NC: similarity on probe answers, top-3 mean, copies by 4-gram overlap above 0.5. A different soft prior could behave differently. Not tried: embeddings, class-level keys.
- Verified-solution replay here adds no new pieces (a solved target's behaviour is already a piece), so the only channel tested is confirmed-pick counts. Real compounding by new pieces needs BUILD/new behaviours: NOT RUN.
- NC arm: 10 orders only (cost). Other arms 50 orders.
- A first run of prep3.py wrote prep3.json and rel.npz into night2/b by a variable name clash (HERE); I moved both here at once and fixed the script. Nothing else in night*/ was changed.

## Files (fork_az/guided/pick2)
PASS_LINES.md, prep3.py (T3 + relation matrix), enum3.py (T3 tied sets), online.py (store, arms, orders), analyze2.py, results_all.md, results_5k.md, dbg2.py + leak_check.txt (PICK1 leak proof), hand2.py, handcheck_raw.txt, NOTES.txt, prep3.json, rel.npz, stats_T3.npz, sets3.pkl, res_all.pkl, res_5k.pkl, lvl.npy. grow1, pick1, g2, e2e, pv4, prove1 untouched. No processes left running.

## 3 best next ideas
1. Tell the owner PICK1's lead is withdrawn; add a leak test (score the arm with the target's own label deleted) as a standing step.
2. Gain must come from new knowledge or better judging of the 13-16 contested targets: ask a judge question on which the tied pieces disagree and the verified-pick pieces differ (idea 3 of PICK1), tested on T3.
3. Compounding needs new behaviours: test BUILD/glue solves feeding memory at 5k on a fixed 60-target subset.
