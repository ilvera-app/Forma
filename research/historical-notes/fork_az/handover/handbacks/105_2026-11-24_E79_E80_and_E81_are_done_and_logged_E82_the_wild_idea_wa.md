time: 2026-11-24T12:51:50.579Z
source: agent-aa2048f1be88ce7dc.jsonl
(helper output, saved verbatim; not owner text)

E79, E80 and E81 are done and logged. E82 (the wild idea) was not run. E79 is strongly positive. E80 and E81 are negative or near noise. I stopped at about 2 h 10 min of the 2.5 h, before the time ran out.

All work is in C:\Users\ilver\Desktop\AI\model\innov\. The decoder copy is in dec/ and the results in t/e79_*, t/e80_*, t/e81_*. m16 and m16b were read only. At most 2 of my own processes ran at once.

**New LOG lines (E79, E79b, E81, E80 appended to model/innov/LOG.md)**

**E79: decoder for fold bodies** (true body = ordinary decoder task: scope = outer inputs + state + element, rows = per-step state_k, element_k -> state_k+1)
- Items: 582 held-out folds with a constant init; 7 of them skipped because the scope had more than 6 inputs. The comparison is against the m15 enumerator on the same items.
- With true states, the decoder closes the fold on all table rows in 319/582 = 54.8%. 259 of those = 44.5% are also equal to the true body on 150 fresh inputs.
- The m15 enumerator closes 111/582 = 19.1% (89 = 15.3% clean).
- By true body size (decoder vs enumerator):

| True body size | Items | Decoder | Enumerator |
|---|---|---|---|
| 3 or less | 88 | 82 | 44 |
| 4 to 7 | 295 | 195 | 58 |
| 8 or more | 199 | 42 | 9 |

- On the 264 folds where m15 predicted the states exactly, the decoder closes 206 (78%) against 72 (27%) for the enumerator. So with predicted states the whole pipeline closes about 35% of all folds (206/582), against about 12% before. That would clear the m15 B1 pass line of 30%.
- The wrong-spec control (outputs rotated by 7) fits 5/160 = 3.1%.
- Caveats:
  - The 7 folds where m15 predicts wrong states were not run.
  - The 35% figure is an estimate. It combines the oracle-state rows with m15's exact-state flag, not a rerun on predicted-state rows.
  - 60 of the 319 closed folds (19%) fit the table but differ from the true body on fresh inputs. That is higher than the 2-5% overfit m16 saw.

**E81: decoder on real concepts**
- Only 205 of 1744 held-out real4 concepts have types the decoder vocabulary can express (60 held out by repo, 145 by file).
- The loop used the even table rows; the odd rows were never shown.
- The decoder fit 54/205 = 26.3% of the loop rows. It was also right on the untouched rows for only 17/205 = 8.3%. For non-constant outputs only, that is 12/180 = 6.7%.
- By split: 7/60 right on untouched rows for the repo-held-out set, 10/145 for the file-held-out set.
- Control on 100 concepts: fit 20% and right on untouched rows 3%. The decoder on the same 100: fit 24% and untouched-right 6%. That difference is not safe.
- Most "fits" are junk, such as mul(IN1,IN1) or eq:str(S:,IN0). The real hits found by eye are mean as a fold of a map, add(IN0,IN1), and append-a-constant (cat(IN0,S:)).
- Verdict: no real transfer beyond trivial cases.

**E80: learning from its own checked work**
- Pool: 260 unseen train-split concepts of size 8-20 (true programs hidden). The decoder, with a label-free accept rule (fits all table rows), accepted 124 of them, 47.7%. Of those 124, 8 (6%) were wrong on fresh inputs.
- I fine-tuned for 1 epoch on 6000 replayed original items plus its own accepted trees x3 (C). The control (B) used 6372 replayed items only.
- Test: 240 held-out items of size 8 or more, one sampling round of 96, correct = also equal to truth on 150 fresh inputs.

| Model | Correct |
|---|---|
| Base | 68/240 = 28.3% |
| B (replay only) | 74/240 = 30.8% |
| C (replay + own work) | 69/240 = 28.8% |

- The per-token loss on 1500 held-out programs did not move (base 1.4401, B 1.4391, C 1.4408).
- Verdict: no gain at this scale. One round of 124 trees on a decoder already trained on 90k true programs adds nothing, and the replay-only control is as good or better. A bigger pool or several rounds is untested.

**Top 3**
1. **E79:** the decoder fills fold bodies the enumerator could not close. 55% with true states against 19%, and about 35% against 12% with predicted states, with a 3% wrong-spec control. This is the strongest result and it is ready to go into the loop. Two cautions: the 19% overfit share is higher than m16's, and the 35% figure is the estimate described above.
2. **E81:** the toy-trained decoder does not carry over to real code. Real concepts are mostly out of vocabulary (205 of 1744 expressible), and only 12 to 17 of those 205 get a program that holds on unseen rows. The decoder-vs-control gap is inside noise.
3. **E80:** self-improvement shows no effect yet (28.8% vs 28.3% base, 30.8% for the replay-only control). It is negative at this scale, not refuted.

**E82 proposal (untested):** use the fold-body decoder inside the m15 loop-template slot, with the m15 head's predicted states as its spec. Keep every candidate checker-verified on fresh inputs, and put the fold overfit rate (19%) under a pass line.

The run files are model/innov/e79_dump.ts, e79_post.ts, e79_sum.py, e81_sum.py, e80_sum.py, e79_go.sh, e81_go.sh, e80_go.sh and e80_evalgo.sh, plus the scripts in model/innov/dec/.
