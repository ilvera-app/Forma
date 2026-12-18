# COMBINED ARCHITECTURE (v1, 2026-11-22)

The one-page design of the whole AI, built from the owner's vision (VISION.md) and ONLY from pieces that passed tests.
Every line is labeled: [PROVEN] Lean, [TESTED] script with pass lines written first, [PROPOSAL] not tested, [OPEN] unknown.
If this file disagrees with VISION.md, VISION.md wins.

## 0. In one paragraph
Words (or an old repo) go in. They become ONE exact root wish: what the project must do at its boundary with the outside world.
The AI keeps the whole project as a TREE OF WISHES: the root is the blurry whole, deeper levels are sharper, the leaves are basic core ideas.
It sharpens the tree level by level, all open wishes of one level at the same time ("diffusion for code").
At each wish a learned model picks a SPLIT; the kernel checks that split alone ("children together give exactly the parent").
So a wrong tree cannot exist, and the cost is the depth of the tree, not the number of lines.
Printers write the finished tree into any language at the very end.

## 1. The parts

| part | what it does | status |
|---|---|---|
| INTENT | words -> root wish; unclear parts resolved without guessing (same-for-all-readings, build-for-all, show choice, ask concrete cases last) | toy [TESTED] intent.ts; Lean [PROVEN] Intent3, Slots3 |
| READ | old repo -> root wish = outside behaviour only (public API, inputs/outputs, effects). No structure, helpers or libraries | toy [TESTED] rebuild; real TS [in progress: readr/] |
| OBJECT | tree of wishes; each node = exact wish + SHARP fingerprint (exact finding) + BLURRY vector (similar/taste) | valid-by-construction [PROVEN] Obj3; sharp finding [TESTED] zoomview; blurry vector role [PROPOSAL] |
| CORE SET | a few dozen fixed ideas shared by all languages (numbers, booleans, text, lists, records, loops-as-folds, calls, outside effects), each with ONE split rule | toy numbers [TESTED]; v1 with text/lists/records [in progress: toyworld/core1/] |
| KERNEL | checks one split at a time; generic over the core set | [PROVEN] Kernel.lean (255 lines, sha a109d06941d54fd4, unchanged), A6: new ideas need no kernel change |
| PROPOSER | learned, untrusted: picks the split per wish, all wishes of a level at once; job = pick BUILDABLE and GOOD splits | toy [TESTED] splitter: 1 try per wish, flat with size; deeper trees / no hand hints / taste [in progress: splitter_v2] |
| PLANNER | whole-repo view: share equal sub-wishes, reuse built pieces, edits touch only their branch | toy [TESTED] rebuild: 0.43x checks, 0 of 7,161 other lines changed on edit |
| PRINTERS | tree -> TypeScript / Python / C / JS, exact JS meaning kept | numbers + Math [TESTED] slice, lang2 (hand-written = TEMPORARY rules; to be learned + checked) |
| CHECKER | final check against the real runtime: old vs new on many inputs incl. special values | [TESTED] 0 mismatches; a test, not a proof (BN2) |
| FRAME | time limit, visible "can't", undo | [PROVEN] Obj.lean A3, A5 |

## 2. The rules that hold it together
- Only fixed: kernel, core set, real runtimes. Everything else learned from data and checked. [OWNER AGREED 2026-11-22]
- Not translation: rebuild from full intent; structure, folders and libraries are free. [OWNER 2026-11-22]
- Probability only picks among legal splits: it can change taste, never correctness.
- Same root wish -> same outside behaviour, every time (the path may differ). [PROVEN] A9 for exact wishes.
- Count hand-written rules; target about zero outside the core set.

## 3. What each test showed (all toy unless said)
| test | result |
|---|---|
| blur the outputs | FAILS (85-90% of information in 2 levels) -> blur the DECISIONS instead |
| split the wish, not the code | 3,000/3,000 exact; without contracts 2-5 hits in 900,000 |
| search engine | 0 wrong, honest "out of time"; but work grows fast with size |
| learned splitter | 300/300 at 7-9 parts with 1 try per wish (trained up to 6); 0 wrong of 4,189 |
| splitter v2 | deep trees (up to 7 levels) still 100% with 1 try; raw-input model (no hand hints) 99.8%; taste training makes code small but costs solve rate (77-91%), back to 98-99.9% with 2 tries |
| blurry vectors for finding | FAIL at scale (87% at 4,096) |
| sharp fingerprints for finding | 100% at all sizes, looks grow with depth |
| READ + REBUILD repos | 2,607/2,607 rebuilt from behaviour only, 0 wrong, whole-repo planning 2.3x cheaper |
| Math built-ins on real code | exact, but coverage 184 -> 185 of 8,435: the wall is outside names -> whole-repo view needed |
| old sequential model (model/) | 98% small, 70% big: error grows with size; DRIFTED from the vision, not polished further |
| T1 thinking steps / T2 one vector per part / T3 alignment loss | no gain / 31-50% exact / worse |
| wish formats F1/F2/F3 (core1) | all lose 8-16% on rare inputs |
| asking the old code edge values + checked pool (core1_fix) | lost intent 8-12% -> 0.8%; small programs 0 |
| + asking at the candidate's own boundaries (core1_fix2) | lost intent 0 on 3 seeds (wrong turns into "can't") |
| learned picker vs run-and-retry | learned needed: 99.7% vs 1.8% at 30 checks |
| size curve 10 -> 10,000 functions | flat 100%, edits cost the same (toy wishes do not get harder with size) |
| taste by training (taste1) | costs solve rate (97.8% best); next: taste as later refinement rounds |
| new kinds of wishes (compgen) | raw-input picker transfers (100%); hand-feature picker collapses on one shift: raw data beats hand rules |
| free training data (data1) | 248k checked records from random core programs, 0 failures |

## 3b. Design decisions fixed by tonight's tests
- The wish handed down the tree stays small (about 4 answers), but READ asks the old code thousands of edge + pool questions before a split is accepted.
- The picker reads RAW wishes (no hand features). Learned order is what makes it fast.
- Taste must not be trained into the first build (it costs solve rate); it goes into later refinement rounds where every version stays correct (being tested: taste2).
- Finding inside the whole repo uses SHARP fingerprints; blurry vectors only for "something like this".
- FINAL CHECK = PROOF FIRST: a rewrite-and-case-split prover tries to PROVE new == old (equiv1: 84% of right builds proven, 0 false "equal" on 194 wrong builds + 1,000 mutants).
  If not proven, the answer is "tested, not proven" (questions to the old code) or "can't". Testing alone always leaves a new family of rare inputs (core1_fix -> outside2).
  The prover's 61 rules are proven in Lean (equiv_lean) from a concrete IEEE double model (ieee_lean), with no number assumptions left (equiv_close).
  The prover is UNTRUSTED: each "equal" comes with a certificate that Lean re-checks (equiv2: 682/683 accepted; 87.5-89.8% of right builds proven; 0 false "equal" ever).
  The translator into Lean is tested 3 ways (cert2: run-both 0 differences, second translator agrees 842/842, 22/22 planted bugs caught), not proven.
- BIG PROGRAMS: not model size (scale1), not time, not first moves (bigwish1: oracle idea at every node still fails 31/40).
  THE BLOCK = a HAND-MADE bank of small pieces. Fix direction: pieces are never listed; any piece is a tree of the fixed core ideas, PROPOSED by a learned maker
  (untrusted, checked like everything else) (propose1 running). No GPU until this is fixed. Inner-part hints (split_hint): owner decides; advice no.
- LAYERS OF PROOF (owner 5g): box = contract (table + length facts), cut = Lean theorem "small boxes give the big box", stuck box sends review UP; per-box check cost flat with size;
  only the changed branch is re-proven (layers1 PASS: 20/20, 166/166 broken cuts rejected, 10/10 repairs). Next: a LEARNED cut/contract proposer; contracts beyond 3 samples.
- METHOD: one builder with switchable parts, tested as COMBINATIONS (owner), on a fixed 4x40 benchmark by size (combo1 harness ready).
- RULES and PIECES both come from DATA, checked by proof: hand-written prover rules close only a few cases each (equiv2) -> rule discovery with Lean proofs (rules1 running).
- INTENT always CONFIRMS: the picked wish is shown back as 3 concrete cases before anything is built (words2: silent wrong wishes 13.3% -> 0 of 1,547; ~3.4 answers per task).
  Unclear sentences are found by disagreement of the reader's top readings grouped by behaviour (92.5% found, 4.9% false alarms).

## 4. Open problems, biggest first
0. [OPEN, MAIN] Building BIG programs (size 26-40) from the wish alone: 12-18% built, 0 wrong. Cause found (bigwish1): hand-made piece bank. Being fixed: propose1 (learned pieces), diffuse1 (review rounds). Goal: built-vs-size flat near 100% (RESEARCH_PLAN.md).
1. [OPEN] REAL WISH FORMAT: examples are not exact for endless inputs. Being compared now: F1 examples, F2 examples + symbolic properties, F3 hidden reference oracle (toyworld/core1/). Owner does not necessarily agree with F1.
2. [OPEN] Split rules for ideas that do not invert exactly (string slicing, hashing, sorting...).
3. [OPEN] Taste: good structure, not just correct (one-decision helpers are different, not better).
4. [OPEN] Outside world in real code (files, network, time, randomness): today a visible "can't".
5. [OPEN] Words -> wish for features and bug fixes (needs a strong reader; Z9 proposal: an existing open model only as the reader).
6. [OPEN] Learning without hand hints, on deep trees (splitter_v2 running).
7. [OPEN] Speed end to end on real repos (measure, never promise 10,000x).

## 5. Road to the first real training run (all CPU, each a small test with pass lines)
1. Real wish format (compare F1/F2/F3). [running]
2. Core set v1 with split rules. [running]
3. READ for real TypeScript modules (text, lists, records; effects refused visibly). [running]
4. Free training data: random core programs -> wishes -> the splits that built them; later real repos; later self-play (propose -> check -> keep).
5. Splitter for the new wishes + a Python printer; train a tiny model on CPU; rebuild small real modules, checked against the original.
Then and only then: a rented GPU for a bigger model (owner decides when).
