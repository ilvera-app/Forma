time: 2026-12-08T01:50:05.024Z
source: agent-aeff6d5126bd2ad9c.jsonl
(helper output, saved verbatim; not owner text)

PICK1 is done. Embeddings (UniXcoder) do NOT help pick among pieces that fit the 20 examples. The main pass line FAILS. The full report is at C:\Users\ilver\Desktop\AI\fork_az\guided\pick1\REPORT.md, with pass lines in PASS_LINES.md (written before any number) and raw tables in results_unix.md.

**Setup**
- My copy of twin+vote reproduces grow1 exactly (39.17 on T1 at all, 10.83 on T2 at all, and the other sizes).
- Tied set = pieces with the best fit to the 20 examples. Sizes: all, 10k, 5k, 2.4k. 7 draws per size below "all", 1 at "all".
- I embedded only the tied pieces of targets where a picker can matter, plus every target's pick: 2,522 pieces, 16 minutes, cached in emb_unix.npz.
- Controls: random tie-break, shuffled embeddings (3 shuffles), same-compute twin+vote.

**Results at T1 "all"** (oracle 45.8, twin+vote 39.2, gap 6.7 points; gains are over twin+vote, 95% paired bootstrap over libraries):
- Centrality of the tied pieces: -5.8 [-10.1,-0.9] over all ties, -2.9 [-6.9,+1.3] inside the twin+vote ties.
- Behaviour-class coherence (the false-friend score): -3.3 [-6.1,-0.8].
- Prior (nearness to confirmed-good minus confirmed-bad picks of OTHER libraries, leave-library-out), inside the twin+vote ties: +2.9 [-0.4,+6.3], which is 44% of the gap. The interval touches 0, so this fails. On T2 it is +0.8 [0.0,+2.1], so no loss there.
- Logistic combo with embedding features: +2.1 [-0.9,+5.2]. The same model without embedding features: +0.4 [-0.9,+2.0].
- At 5k the best arm (the prior) reaches 33% of the gap with lower end +0.06. I do not credit that to embeddings.

**Why embeddings get no credit**
- The shuffled-embedding control keeps the "this exact piece is already a confirmed pick" identity, so the prior arm is not cleanly separated from its control (+1.0 [-2.0,+4.2] at T1 all).
- I added an exact-lookup arm with no embeddings. It gets +3.3 [+1.2,+5.8] at T1 all (50% of the gap) and +2.0 [+1.0,+3.1] at T1 5k.
- When the exact piece and near copies (cosine above 0.98) are removed, the prior goes negative: -2.5 [-6.3,+1.2] at T1 all and -1.0 [-2.7,+0.7] at T1 5k. So the gain comes from the lookup, not from meaning.
- The lookup arms were added after I saw the shuffled control, and I tried 16 arms. The lookup is therefore a lead to re-test on a fresh target set, not a pass.

**Hand check of 20 changed picks** (lookup arm vs twin+vote, my own reading):
- 29 picks changed in total across T1 all, T2 all and T1 5k; I read a random 20.
- 12 of the 20 are new picks that rebuild where the old pick did not. 10 of those are real same-meaning functions. 2 are probe coincidences (isFinite vs isNumeric; mapKeys vs indexBy).
- 1 has both picks fine, 7 have both failing, and 0 are worse.
- Across all 29 changes, no target was lost.
- Caveats: sibling packages share good pieces (trimStart, trimEnd and trim-right-x for example), and the picks it learns from only exist after other targets have been solved.

**Not run**
- Qwen3-Embedding: skipped. UniXcoder's meaning-only part is negative, so a better model would not change the lookup result. It would take about 2.5 h on this PC.
- No number is claimed for it.

**Limits**
- UniXcoder only, seed 0 only, and 64 contested targets on T1 at "all", so the intervals are wide.

Files are in C:\Users\ilver\Desktop\AI\fork_az\guided\pick1\. The other folders (grow1, g2, e2e, pv4, night*) were only read. No processes are left running.
