time: 2026-11-25T06:32:58.978Z
source: agent-a2e5d80173f76adbd.jsonl
(helper output, saved verbatim; not owner text)

## Summary (W1: widen the learned model's language) — mixed result: 3 pass lines PASS, 5 FAIL
1. WIDER LANGUAGE WORKS FOR COVERAGE. Real concepts the vocabulary can express: train 10.1% -> 44.8% (4,622 of 10,326), held 8.8% -> 58.2% (517 of 888). P1 and P2 PASS.
2. What was added: ANY/union sort with typeis/case/up (13 shapes incl. opaque fn/cls/map/set/big), list-of-any, 52 runtime primitives as P: tokens (trim, toUpperCase, split, indexOf, Math.* ...), 70 real string literals + 25 number literals, records with any number of fields. Vocabulary 136 -> 492 tokens, 24 -> 72 types.
3. NOT added (cut for time): maps/objects with string keys, the empty-record "object" type (1,146 train concepts), functions as arguments. No FAIL rows as an output class.
4. AIMED INPUTS (the trivial-fit killer) work: they refuted 77 of T1's 141 "exact-checked" pairs (55%; innov35 got 31% with a weaker version). P8 PASS.
5. SOLVED on held repos (exact vs the real function, aimed inputs, non-constant output): 30 of 517 expressible. Line was 33. P3 FAIL (by 3). Old figure was 11 (weaker check).
6. Hand check of 30 solved: 23 truly right. Line 25. P5 FAIL. All 7 wrong ones are the same kind: string functions that only change special inputs (stripColor, nameToHex, reduceHexValue, template, reduceUnescapedString) fitted by "identity", plus 2 junk fits.
7. Independent recheck with new seeds: 0 of the 30 differ. P6 PASS. (Only 1 of the 42 constant-output "exact" ones differed.)
8. LOOP REGRESSION: 12-layer no-pool loop, e139 config, W1 net with old-vocabulary mask: 148 of 186, WRONG 0. Line 160. P7 FAIL. Control (old G2 net, same harness): 166, WRONG 0. So W1 training costs about 18 roots in the old loop. WRONG 0 held in all 3 loop runs.
9. Train solved (P4 line 250): NOT measured in full (too slow). On a random sample of 1,800 train items: 77 solved (4.3%); projection about 200 for all 4,622 (below 250). Counted as FAIL.
10. Verdict: the language widening is real (coverage x4.4 and x6.6) and the net already uses it (typeis, case, prims, sum fold), but the net is still too weak: solved concepts are mostly small type tests and one-call primitives.

## Pass lines (PASS_LINES.md was written before the final runs, never changed)
| Line | Need | Result | |
|---|---|---|---|
| P1 expressible train | >= 40% | 44.8% (4,622/10,326) | PASS |
| P2 expressible held | >= 40% | 58.2% (517/888) | PASS |
| P3 solved held, exact, aimed, non-constant | >= 33 | 30 | FAIL |
| P4 solved train | >= 250 | 77 in random 1,800-sample (projection ~200), not run in full | FAIL |
| P5 hand check 30 | >= 25 right | 23 | FAIL |
| P6 recheck new seeds, all solved | 0 differ | 0 of 30 (non-constant) | PASS |
| P7 loop e139 config | >= 160, WRONG 0 | 148, WRONG 0 | FAIL |
| P8 aimed refutes T1 pairs | >= 20% | 77 of 141 = 55% | PASS |

## Tables
Coverage (type-level census, coverage.py, train / held, % of all concepts): +any/union 33.9/45.9, +opaque members 36.9/48.5, +list of any 45.7/59.5, +many-field records 46.5/62.5, +empty record "object" 55.9/70.3. Built vocabulary (not census) gives 44.8/58.2 because rows must also stay inside the sorts (>= 8 rows). Blockers (train): 3,533 have no table (methods), 1,146 empty record, 437 class instances/other, 425 rows < 8 after the sort filter, 125 type not in vocab, 38 > 6 inputs.

Re-run jobs: 85% of expressible concepts can be re-run on the real function (reader job, or a job built from repo/file/name/scope types and trusted only if a replay on the table inputs reproduces >= 90% of the rows). 77% of built jobs pass the replay.

Held, final net w1b (K300, 6 rounds), 517 expressible items:
| status | count |
|---|---|
| solved (exact, non-constant) | 30 (27 decoder, 3 edge split, 0 affine) |
| exact-checked but constant output (not counted) | 42 |
| refuted by the real function | 14 |
| lost after counterexample rows | 55 |
| open (no program found) | 347 |
| no re-run job | 29 |

Ablation on the same held items (K150, 3 rounds, older aimed set, 235 common items): old G2 net inside the W1 language 11 solved; W1 net after synthetic training (w1a) 14. So the widened language and the realiser give most of the gain; training adds a little. Round-1 labelling of 1,800 random train items with w1a: 77 solved non-constant, 142 constant-output exact, 13 of 219 refuted when the stronger aimed set was applied afterwards; 58 clean pairs went into training of w1b.

Training: w1a = warm start of G2 long_m3_D3 (remapped exactly: accuracy identical on old held data) + 137k old items (remapped) + 17.6k synthetic items x3, 8,000 steps. w1b = w1a + 27.8k synthetic x2 + 58 real checked pairs x40, 10,000 steps. Old toy held loss 1.448 -> 1.489 (w1a) -> 1.555 (w1b): the net forgets some toy skill, which matches the loop drop.

## 5 real examples (read by hand)
1. es-toolkit sum: fold(p0, 0, (acc,e) => add(e, acc)) over list<num>. Right.
2. fp-ts isOutOfBound(i, as) = i<0 || i>=as.length: if(lt(p0,0), true, le(llen(p1), p0)). Right (checked on NaN, Infinity too).
3. es-toolkit toUpper: prim("s_toUpperCase", p0): the real runtime call. Right.
4. ts-pattern isNonNullable: obfuscated but correct on all 13 shapes: if(typeis num, true, isInteger(case p0 of ...constants)). Right but ugly (overfit to the finite sorts).
5. WRONG: polished reduceHexValue / tinycolor stripColor / voca reduceUnescapedString were "solved" as identity: the real functions only change special strings (#aabbcc, ANSI codes, &lt;) that the aimed inputs never produced. Aimed inputs reduce but do not remove trivial fits.

## Limits (plain)
- "Solved" means: equal to the real function on the sorts the language knows, on inputs where the real function does not throw (it throws on many any-typed inputs; those are skipped and counted, e.g. 2,189 of 7,036). Program values on throwing shapes are junk (e.g. isKeyedCollection). Failures are not modelled.
- Real functions that return objects, class instances or errors are outside the sorts; rows with such outputs are dropped; those concepts stay unsolved.
- Aimed inputs are literals, regex characters, numbers and random concatenations; they miss patterns like "7 chars with doubled pairs". 7 of 30 hand-checked were such trivial fits.
- P4 not run in full; P7 net family differs from the e139 numpy net (control = G2 torch net, 166). The held p3 = 30 uses K300/6 rounds; ablation numbers use K150/3.
- Held "before" 11 of 78 used a weaker check and a hand-free T1 realiser, so 30 vs 11 is not like for like.
- Only 58 real pairs trained (T1 already showed tiny real label sets do not move the net).
- Honest next steps (proposals): add objects/maps (1,146 concepts), failure as an output class, regression guard (replay old data heavier or mix-weight search) to keep the loop at 166, and a mutation-based input generator that perturbs table inputs toward the output-changing branch.

## Files (C:\Users\ilver\Desktop\AI\w1\)
PASS_LINES.md; coverage.py (census), expressible.py, mkvocab.py, dump_old.py, warm.py; lib/ (sorts.py, m16lib.py = W1 vocabulary/grammar, common.py, remap.py, synth.py, prep_w1.py, realise1.py, aimed.py, jobs1.py, recheck1.py, p8.py, handcheck.py, summ1.py, srv.py, tnet2.py/train2.py copies); ts/ (w1srv.ts evaluator + exact checker, prims.mjs); loop/ (e139 copy with torch net: full.sh, run2.sh, dec.py); data/vocab/vocab.json; runs/ (warm.pt, w1a.pt, w1b.pt, logs); out/ (final_held_0/1.jsonl, train_r1_*.jsonl, held_warm.jsonl, held_w1a_0.jsonl, final_held_recheck.json, p8_strong.json, expressible.txt, coverage_census.txt); loop/out/ (w1a_loop, w1b_loop, ctl_old jsonl+logs).

## Re-run
1. python mkvocab.py; python expressible.py; python coverage.py
2. python warm.py (warm start + remap); lib/synth.py N out.pkl seed (x6); lib/prep_w1.py data/syn_all2 syn a..f.pkl
3. train: ./train_w1.sh w1a $W/runs/warm.pt 8000 "$W/data/syn_all|$W/data/syn_all/all.npy*3" (then w1b from w1a, 10000 steps, syn_all2 x2 + real_r1 x40)
4. held eval: cd lib; RK=300 RHR=6 python realise1.py ../runs/w1b.pt ../out/final_held_N.jsonl held N 2 (N=0,1); python summ1.py ...; python recheck1.py ...; python handcheck.py ... 15 SEED; python p8.py out.json
5. loop: cd loop; DECNET=C:/Users/ilver/Desktop/AI/w1/runs/w1b.pt DECDEDUP=1 VMEMO=1 bash full.sh TAG 5; python summ.py TAG (control: full_old.sh). CPU rule kept (2 threads, Idle priority, at most 2 processes).
