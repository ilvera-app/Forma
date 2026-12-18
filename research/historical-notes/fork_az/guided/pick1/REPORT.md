# PICK1 report (2026-12-08). Short and plain.
Pass lines were written first: PASS_LINES.md. Raw tables: results_unix.md (all sizes, all arms). Hand check: handcheck_raw.txt.

## Verdict in one line
Embeddings (UniXcoder) do NOT help pick among pieces that fit the 20 examples. The meaning-based arms are equal or worse than twin+vote. MAIN PASS LINE: FAIL. One side finding: a plain LOOKUP (is this exact piece already a confirmed good pick for another target?) closes 39-50% of the oracle gap on T1. That is not an embedding result and was added after I saw the controls, so it is a lead to re-test, not a pass.

## What was run
- Same stored-output harness as grow1. My copy of the twin+vote picker gives the exact same numbers as grow1 (39.17 / 29.29 / 36.19 / 22.32 on T1; 10.83 on T2 all). Checked by script.
- Tied set = pieces with the best fit to the 20 examples (shortest 300 kept). Sizes: all (12.3k), 10k, 5k, 2.4k. T1 and T2. 7 random draws per size (seed 0); 1 at all.
- Only pieces that matter were embedded: tied pieces of "contested" targets (tie has both a piece that rebuilds and one that does not) plus every target's pick. 2,522 pieces, UniXcoder mean-pool, 512 tokens, 16 minutes, cached (emb_unix.npz). For non-contested targets every picker gives the same result, so nothing is lost.
- Controls: random tie-break (exact expectation), shuffled embeddings (3 shuffles), same-compute twin+vote.
- Qwen3-Embedding: NOT RUN (see below).

## Results, T1 and T2 at "all" (points over twin+vote, 95% paired bootstrap over libraries)
T1 all: oracle 45.8, twin+vote 39.2, find 33.8. Gap (oracle minus twin+vote) = 6.7 points (about 16 targets).
| arm | T1 all gain [95%] | share of gap | shuffled-embedding gain | T2 all gain [95%] |
|---|---|---|---|---|
| random tie-break | -8.2 [-11.6,-4.9] | | | -3.2 |
| shortest (find) | -5.4 [-8.5,-2.8] | | | -2.5 |
| vote | -2.9 [-5.3,-0.9] | | | -2.9 |
| (a) centrality of all ties | -5.8 [-10.1,-0.9] | -88% | -8.5 | -2.9 |
| (a) centrality inside twin+vote ties | -2.9 [-6.9,+1.3] | -44% | -1.8 | 0.0 [-1.7,+1.7] |
| (b) class coherence (false friend score) | -3.3 [-6.1,-0.8] | -50% | -3.5 | -2.5 |
| (c) prior: nearness to confirmed good minus confirmed bad picks of OTHER libraries, inside twin+vote ties | +2.9 [-0.4,+6.3] | 44% | +1.0 [-2.0,+4.2] | +0.8 [0.0,+2.1] |
| (c) same, over all ties | -0.8 [-4.9,+2.9] | -13% | -2.5 | -1.3 |
| (d) centrality+prior inside twin+vote ties | +0.4 [-3.4,+4.6] | 6% | -0.7 | +1.3 [0.0,+2.9] |
| (d) logistic model, base features (length, twin, vote, class size), leave-library-out | +0.4 [-0.9,+2.0] | 6% | | 0.0 |
| (d) logistic model, base + embedding features | +2.1 [-0.9,+5.2] | 31% | +1.3 | -1.3 [-3.1,+0.4] |
| CONTROL-ONLY: exact lookup, no embeddings (prior_id) | +3.3 [+1.2,+5.8] | 50% | | +1.3 [0.0,+2.8] |
| CONTROL-ONLY: prior, exact piece removed | -2.5 [-6.3,+1.2] | -38% | | -0.8 |
| CONTROL-ONLY: prior, exact + near copies (cos>0.98) removed | -2.5 [-6.3,+1.2] | -38% | | -0.8 |

At 5k (T1, 7 draws): oracle 34.5, twin+vote 29.3, gap 5.2. Best embedding arm (prior, inside ties): +1.7 [+0.06,+3.4] = 33% of gap; shuffled control +1.3 [-0.1,+2.8]; exact lookup +2.0 [+1.0,+3.1] = 39%; exact piece removed -1.0 [-2.7,+0.7]. Centrality -1.4 to -3.7; coherence -2.7. 2.4k and 10k look the same (lookup +1.4 and +3.1; meaning part negative). T2 at 5k: prior +0.8 [+0.2,+1.7], lookup +0.8 [+0.2,+1.8], meaning part -0.2.

## Pass lines
- MAIN (T1 all, best embedding arm closes >= 25% of gap with interval above 0, no loss on T2): FAIL. Best arm picked on T1 is the prior inside ties: 44% of gap but interval lower end -0.4 (fewer than 240 targets, 16 targets of room). T2 no loss (+0.8, lower 0.0) but the T1 half fails.
- SECOND (5k): the number passes (33%, lower +0.06) but I do NOT credit it to embeddings: see next lines.
- CONTROL LINE: the shuffled-embedding control is positive at 5k (+1.3) and the prior arm is not clean against it. Reason: shuffling keeps "this exact piece is in the good set" (sim 1 to itself). The control I added (exact lookup, no embeddings) gets the same or more gain (+3.3 / +2.0), and with the exact piece and near copies removed the gain goes NEGATIVE. So the gain is a lookup, not meaning. Verdict: embeddings do not help.
- Honest note: the lookup arms (prior_id, noself, nocopy) were added after I saw the shuffled control; they were not in the pass lines. Many arms (16) were tried; the best looked at post hoc is a lookup, so its +3.3 [+1.2,+5.8] has some selection luck in it.
- Qwen3-Embedding rule ("only if UniXcoder helps"): the prior arm's point gain was positive, but the meaning-only part is negative, and the lookup does not need a better model. NOT RUN (it would be about 2.5 h on this PC). No number claimed.

## The lookup lead (not an embedding result)
Rule: inside the twin+vote ties, prefer a piece that was already the confirmed (held-out checked) pick of ANOTHER library; avoid pieces that were a confirmed failed pick. Leave-library-out, so a target never uses its own library. T1 all: 11 of 64 contested picks changed: 8 better, 0 worse. +3.3 [+1.2,+5.8] = 50% of the gap. T2 all: 6 changed, 3 better, 0 worse (+1.3 [0.0,+2.8]). 5k: 12 changed, 7 better, 0 worse. Never lost a target in 29 changes. Caveats: related packages (trimStart / trimEnd / trim-right-x, voca vs reverse-string) share good pieces, so this is partly "a sibling already solved it"; it needs verified picks from other targets first (a real system would have them only after other jobs ran); 29 changes is small. Next: re-test with a fresh target set and a freshly written line.

## Hand check of 20 changed picks (lookup arm vs twin+vote; my reading, random 20 of 29 over T1 all, T2 all, T1 5k)
- 12 new pick rebuilds, old pick did not. Of these 10 real (real same-meaning function: trimEnd, trimStart x2, trimRight, escapeHTML, words, json5 stringify vs json11, voca reverseGrapheme vs reverse-string, unescapeHtml vs decodeHTML, mdurl encode vs micromark normalizeUri (cousin)). 2 are probe coincidences (isFinite vs isNumeric; mapKeys vs indexBy: different meaning).
- 1 both fine (native Array vs Array.of: probe coincidence). 7 both fail (both false friends). 0 worse.
- In the 10 real ones the old pick was a short regex one-liner or a wrapper (`trim-whitespace:leading`, `ramda:reverse`) that matched the 20 examples by luck.
- Not hand checked: the embedding arms (no change they made was positive in total).

## Why meaning arms fail (my reading, not tested)
Tied pieces already behave the same on the 20 examples and the vote questions; false friends look like the true piece in code too (same shape, same words). The consensus of the tie is dominated by the many near-copies, so the centre is a popular piece, not a correct one. Shortest and most central are both "typical", which is exactly what false friends are.

## Honest limits
- UniXcoder only. Stored outputs only; no code executed. T1 at "all" has one draw (the full memory is fixed), 240 targets, only 64 contested, so intervals are wide.
- Sizes use seed 0 only (grow1 had 3 seeds).
- Learned arms (logistic model) use 5 to 10 features, trained leave-library-out on contested targets of T1+T2; no tuning.
- Controls were checked by reading numbers; I did not re-derive the oracle (it equals grow1's 45.8 / 14.6).
- Prior arms use labels of other targets' picks (held-out checks); leakage across sibling packages is possible (see above).

## Files (fork_az/guided/pick1)
PASS_LINES.md, enumsets.py (tied sets, checked identical to grow1), common.py, embed_pieces.py, emb_unix.npz (2,522 vectors), analyze.py, results_unix.md (final), results_unix_v1.md (first run without the lookup controls), hand.py, handcheck_raw.txt, sets.pkl. grow1/, g2/, e2e/, pv4/, night*/ untouched (read only). No processes left running.

## 3 best next ideas
1. Test the lookup prior on a FRESH target set (new line written first) and with sibling packages removed too.
2. Build the prior from many more confirmed pieces (every solved target adds one): it grows with the run, which is the kind of loop that can compound.
3. Spend the judge questions differently: for the 7 targets both pickers fail, ask a question on which the lookup-good and the tied pieces disagree.
