time: 2026-11-25T09:58:26.456Z
source: agent-ae1a266c48ff6635b.jsonl
(helper output, saved verbatim; not owner text)

E161-E163 are done. I stopped after about 1h20, not the full 2 hours, because the answer was clear. Everything is in model/innov/e161/. LOG.md has the new lines E161, E161b, E162 and E163, and I sent main a message after each.

**What I built**
- **Attention model:** every table row is a token (6 visible rows, typed value encodings for 6 inputs plus the output). Seven type tokens are added. A 2-layer transformer runs over them, and the decoder cross-attends with 4 heads at every step.
- **Baseline:** the same decoder with the old hand-built spec vector.
- **Data and size:** both use the same 37k synthetic items, 1000 held real items, and the same steps and seed. The attention model has 0.86M parameters and the baseline has 1.23M.

**Numbers (held items, 250 per size bucket)**

| | hand features | attention |
|---|---|---|
| Teacher-forced loss, 3000 steps | 2.155 | 2.119 |
| Teacher-forced loss, 6000 steps | 2.209 | 2.220 |
| Sampling proxy, 3000 steps | 0.501 | 0.484 |
| Sampling proxy, 6000 steps | 0.508 | 0.527 |
| Odd-float items (520), 6000 steps | 0.502 | 0.517 |
| Bool-output items (76), 6000 steps | 0.513 | 0.461 |

- **Verdict:** this is a tie. One item is 0.1% and the standard error is about 1.6%, and the sign flips between 3000 and 6000 steps.
- **Overfitting:** both models overfit the synthetic training data. Training loss is about 1.25 and held loss is about 2.2.
- **Equality flags:** I added row flags for "output equals input k". Switching them off changed nothing (0.491 vs 0.484).
- **Caveat:** my "odd-float" and "bool" items come from the held set, which is mostly solvable. They are not the 28 never-solved concepts, which have no teacher-forced targets, so I could not test those.

**E162, where the decoder looks**
- It spends about 45% of its attention on the row tokens and about 55% on the type tokens.
- No single row gets more than about 14%.
- Rows with NaN, Infinity or half-step values get no extra attention (32% against 35% if spread evenly).
- Solved and hard items look the same (rows 41% vs 48%). I only found 24 items that teacher-forcing gets fully right.
- The five worst-loss items are all "output is the empty list" cases.
- Plain words: attention is spread out and driven by types, as in E160b. Nothing points at the odd rows.

**E163, surprise**
- The AUC for unsolved vs solved is 0.632 with attention and 0.637 with hand features. There is no rise, and it is not near 0.82.
- The 0.82 came from E158's real concepts on the e155 stack. My set is different, so the two numbers are not directly comparable.

**Top 3**
1. A decoder with attention over rows matches the hand-feature decoder with about 30% fewer parameters and no hand-made relation features. It is not better, so this encoder alone does not fix the never-solved kinds.
2. Attention does not look for the odd rows. The missing piece is probably the operation and constant vocabulary (abs, min, max, round, more constants), as E160c proposed. A richer encoder will not supply it.
3. Overfitting to synthetic data is the main limit, since the gap between train and held loss is large for both models. The next test is real or noisier data, or the hard 28 with an enlarged vocabulary.

**Files**
- Code: m161.py, enc161.py, prep161.py, samp161.py, insp162.py, surp163.py.
- Outputs: runs/ holds the model files (*.pt), the logs, L_*.jsonl and insp162.txt.
