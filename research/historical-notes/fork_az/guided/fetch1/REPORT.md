# FETCH1 REPORT (2026-12-08). Plain words. Pass lines: PASS_LINES.md (written before any result; 5 amendments, each written before the results it covers).

## One line
Steered fetching is NOT better than random fetching of the same size. It is about 2.5 to 3 times CHEAPER per piece (fewer packages to download), but the pieces help the real score the same: S minus R = +0.7 [-1.3,+2.7] on T1 and -0.7 [-3.3,+2.0] on T2 (line was +2.0 with the interval above 0). More knowledge simply helps log-linearly; how it is chosen made no provable difference here. No leak found.

## What I did
- Steering input: only the 5,484 experience wishes (libraries not in T1/T2/T3). 4,265 of them are MISSING (78%): no correct piece in the NON-test part of memory (I did not let test-library pieces count, so the list cannot carry test information). Steering used their name words, and the 5 nearest memory pieces by the 20 example answers (test-library pieces and test-family wishes removed; the code only reads wishes.json).
- One pool for all arms: 68.6k unseen npm packages (old search list + npm keyword search for the missing wishes' words).
- Arms: S steered (name, keywords, description, family, depends-on, neighbour words, idf weighted), R random draw from the same pool, P popularity (npm downloads), N name-words only.
- Ingest: copied G2 farm (npm tarballs, no install scripts, node --permission no writes/child processes, downloads deleted) + PROVE2 T1 check (replay, order, zone, real clock/random, fresh inputs) and a widened class key. 14,064 packages installed, 10,382 exports, 6,573 verified, 5,991 pass T1 (582 quarantined, 8.9%). 2.75 GB downloaded (cap 8), disk never below 99 GB, about 2 h wall.
- Final arms: S 2,000 pieces (3,587 packages walked), N 1,892, R 1,508, P 1,002. Budget I set: <= 2,000 per arm (amendment 1), and package caps (amendment 3-4); R and P could not reach 2,000 at 5,000 packages. So not "3,000 each".
- Evaluation: frozen T1 (240), T2 (240), T3 (400); strict removal on the NEW pieces too (library, relatives, dependencies, repo, author, near copy > 0.5, same family; 0.2% of new pieces removed per target on average); picker twin+vote; 3 picker draws; paired bootstrap over libraries (2,000).

## Pass lines (nothing rounded)
| line | needed | got | result |
|---|---|---|---|
| F1 S-R at equal pieces (1,508 each) | >= +2.0 on T1 or T2, interval above 0 | T1 +0.7 [-1.3,+2.7]; T2 -0.7 [-3.3,+2.0] | FAIL |
| F2 leak clean | gain survives deleting same-name pieces | F1 failed so not testable; see leak below | not applicable |
| F3 S beats name-only (1,892 each) | >= +1.0, interval above 0 | T1 +0.7 [-1.4,+2.7]; T2 +1.0 [-1.3,+3.4] | FAIL |
| F4 strong-twin coverage S-R | >= +2.0, interval above 0 | T1 +0.8 [-0.8,+2.6]; T2 -0.4 [-2.5,+1.7]; T3 +0.5 [-0.7,+1.8] | FAIL |
| F5 cost, F6 curve | reported only | below | reported |
Also (not pre-registered, so only a hint): all three sets pooled (880 targets): S-R at equal pieces +0.2 [-0.9,+1.3]; at equal packages (3,000 each) +0.8 [-0.3,+1.8]; S minus popularity at equal packages +1.5 [+0.5,+2.6] (popularity is the worst arm: it fetches big framework packages).

## Rebuilt % (picker twin+vote; old memory only = T1 39.3, T2 10.1, T3 10.7)
| size | T1 S / R / N / P | T2 S / R / N / P | T3 S / R / N / P |
|---|---|---|---|
| 1,002 pieces each | 40.4 / 39.4 / 39.7 / 38.6 | 11.1 / 12.6 / 10.7 / 10.4 | 12.2 / 11.8 / 12.0 / 11.1 |
| S at 2,000 | 40.0 | 12.6 | 12.9 |
| vs old memory, pooled | S at 2,000: +1.9 [+0.9,+3.0]; R at 1,508: +1.5 [+0.6,+2.5]; N at 1,500: +1.0 [+0.1,+1.8] | | |
Reading: any 1,500 to 2,000 new real pieces add about +1.5 to +2 points (that is the log-linear line: 0.2 of a doubling, about +6 per doubling). Steering does not change that line by a size I can see. Differences between S, R, N are all inside the noise (about +-2 points on 240 targets). "I know and I am right" and strong-twin coverage tables: fetch1/results.md (same picture).

## Leak test (steering must not see the test)
- Steering code reads wishes.json only; missing wishes in a T1/T2/T3 family dropped (505 dropped, 3,760 steer); neighbour pieces from test libraries removed; "missing" counted against non-test memory.
- Check on the result: pieces that strict removal drops for at least one target (= related to a test target): S 20.8%, R 27.1%, N 11.4%, P 27.1%. So steering did NOT pull in more test relatives than random. 
- Label deleted (every piece with the same function-name words as the target removed, old and new memory): scores fall by 6-7 points for every arm incl. old memory (same-name twins in other libraries are real twins), S-R stays T1 +0.4 [-1.6,+2.4], T2 -2.4 [-4.9,+0.1]. No sign that S lives on same-name copies more than R.
- I read 40 flipped targets (new piece chosen, answer changed; names only, not code): 36 gained, 4 lost; e.g. slug-lib-js:deslugify rebuilt by @mikuphproject/slugify:deslugify. S 20 gained / 2 lost, R 16 / 2.

## Cost (F5)
| arm | pieces | packages walked | MB downloaded (own packages + share of dependency downloads) | MB per piece | extra rebuilt targets over old memory (of 880) | MB per extra target |
|---|---|---|---|---|---|---|
| S steered | 2,000 | 3,587 | 439 | 0.22 | 17 | 26 |
| N name-only | 1,892 | 4,899 | 805 | 0.43 | 13 | 62 |
| R random | 1,508 | 4,751 | 1,001 | 0.66 | 14 | 71 |
| P popularity | 1,002 | 4,757 | 935 | 0.93 | 1 | 935 |
Steered gives 0.56 pieces per package, N 0.39, R 0.32, P 0.21. Cheaper downloads is the real, repeatable gain of steering. Gains per piece are equal within noise (target counts 17 / 13 / 14 are not different).

## Experience-wish coverage curve (F6): share of the 3,760 missing experience wishes that get a correct piece (family and near copies removed) from the first k pieces
| k | S | R | P | N |
|---|---|---|---|---|
| 500 | 1.0 | 1.1 | 1.3 | 1.1 |
| 1,000 | 2.2 | 2.2 | 2.4 | 2.1 |
| 1,500 | 3.5 | 3.2 | 2.4 | 2.9 |
| 2,000 | 4.5 | (3.2 at 1,508) | (2.4 at 1,002) | (3.9 at 1,892) |
Plain: 2,000 pieces close only about 4% of the missing list. The missing list is long (3,760); at this pace it is a 100k-piece job, not a 2k-piece job. Steering is slightly ahead of random at the end (not tested for significance).

## Honest verdict
Steering is no better than random fetching at this size (as the question allowed for). "More knowledge" is log-linear and the amount is what counts: about +6 to +7 points per doubling; 2,000 pieces are 16% of memory, so about +1.5 to +2 points. Steering made each piece cheaper to get (about 2.5x fewer MB per piece, 2.7x per extra target), not more useful.

## Limits (said plainly)
- Not 3,000 per arm: 2,000 (S), 1,892 (N), 1,508 (R), 1,002 (P). Main pairs use equal pieces (S-R at 1,508, S-N at 1,892; all-arm at 1,002), set in amendments before results.
- Power: 240-target sets, +-2 points noise. A true +1 point steering gain would not show. At 2,000 pieces only about 17 extra targets of 880 flip.
- npm answered "too many requests" (429) when I fetched metadata too fast: metadata exists only for 27k of the 68.6k pool names (top 12k by name score + the first 19.7k pool names); packages without it are ranked by name only in S (this can only weaken S). Popularity has no number for scoped packages (0).
- T1 here = PROVE2 checks T1 (+ class key run); no gen3 audit, no T2 original comparison, no independent audit of the new pieces' error rate (PROVE2 saw 0.4-2% bad). New pieces (e.g. 582 quarantined = 8.9%) are not 99.99%.
- Experience wishes are harder than T1 (78% have no correct piece against non-test memory), so steering by them may point at hard, far things; popular behaviour classes (where test targets live) might need the opposite signal. Untested.
- Numbers come from my scripts; hand check was names only.

## Files (all in fork_az/guided/fetch1/)
PASS_LINES.md, wishes.py/json (experience wishes), pool.py, rank.py (arm formulas, rank_*.json), farm.py + armlib.py (ingest, resumable), assemble.py, newexcl.py (removal for new pieces), evalf.py, covcurve.py, leakprov.py, handcheck.py/txt, analyze.py -> results.md (all tables with intervals), eval_out.json, chunks.jsonl, progress.md, data/ + units/ (6,573 verified pieces, 145 MB). Nothing is running. Not touched: e2e, pv4, night*, g2, k1, prove2, system2, Lean kernel, Ilvera OS.

## Next ideas (proposals, untested)
1. Steer to popular behaviour classes instead of missing words (self2 found targets live there): fetch packages whose functions share the fingerprints of the most-wished classes; test at the same size.
2. Make steering buy gain per piece: rank by "probably not a near copy of memory but same class as a missing wish"; needs a way to see a package's behaviour before fetching (cheap probe download of small packages first).
3. If the goal is just score: fetch big and cheap (steered is 2.5x cheaper per piece), 20-40k pieces for +10 points.
