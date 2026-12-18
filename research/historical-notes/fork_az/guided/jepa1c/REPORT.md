time: 2026-12-11T09:34:24.989Z
source: agent-ab1449dd0d84ec4c3.jsonl
(helper output, saved verbatim; not owner text)

# JEPA1 report (09:45 to 10:35, CPU only, BelowNormal; no processes left running; disk C 102 GB free)

Folder: `C:\Users\ilver\Desktop\AI\fork_az\guided\jepa1c\`. PASS_LINES.md was written before any encoder run. Write refused REPORT.md, so the full report is here. [POST-HOC] marks changes made after the pass lines. sort2, sort3 and sort4 were not changed; the code is copied to `lab\`. A milestone line is in fork_az/MASTER.md.

## 1. Answer
- **Training on "different programs, same behaviour" helps a little against typing.** On program text it puts more behaviour in the embedding than masked copies or next-token. But it is weak: R@1 is .53, and behaviour explains only 11% of the variance.
- **No text model can see a one-token change that flips behaviour.** For every text model, and for bag of tokens, a "false twin" sits nearer than a real same-behaviour program almost 100% of the time.
- **Running the code fixes most of that, but the raw probe fingerprint is still better.**
  - Learned trace embedding: R@1 .98, confusion .18.
  - Raw fingerprint: R@1 1.0, confusion 0.
- **The JEPA does not close the transfer gap.**
  - Desc-rank tasks: rank of the first good decision is 1.5, but plain bag of tokens also gets 1.5. The nearest program text is simply the ascending-rank start program.
  - Dedup: the text JEPAs are worse than random (43 vs 16.9). The raw fingerprint is best at 8. The trace JEPA with related pairs only matches it (8 in 3/3 seeds) and never beats it.
- **Two findings change the sort3 story:**
  1. sort3's "desc-rank got worse with training" came from training only on its own tries. With dense labels (I computed all 117 decisions on the 38 pool tasks), the plain facts guide already transfers: 7.2 (12.0 strict) vs random 27.
  2. Several of sort3's "held-out combinations" have the SAME behaviour as training tasks: r_desc_min = r_asc_max, r_desc_max = r_asc_min, and e_desc_X = e_asc_X (only the input domain differs). Part of the old "transfer" was not transfer.
- **No compounding (T4, simulated).** Some curves fall for 3 rounds, then rise again. Dedup gets worse with rounds.

## 2. Setup
- **Behaviour:** the outputs of a task's correct program on 60 probe inputs (values 0..2, length 1..8, rest sorted, so every task's input rules are met). The 171 tasks fall into only **25 behaviours**.
- **Held out:** every behaviour that contains any r_desc / e_desc task, or dedup (9 behaviours). All their programs, and the 7 fixed suite tasks, are kept out of every training pair.
- **Corpus (3334 programs):**
  - 38 start programs.
  - 1028 correct split programs from dense labels (different algorithms, same behaviour).
  - 2268 rewrites, each checked on the probes: rename variables, negate an if and swap its branches, swap a comparison, swap the order of + and *.
  - 681 false twins: one comparison or constant changed, and the behaviour checked to change.
- **Text encoders (all the same size):** token + position embedding, 3 residual dilated conv layers, d=64, mean pool. 600 steps, batch 64, gradient clip 1.0, VICReg anti-collapse, head k=8. Views trimmed (keep 50-100%) and 15% masked.
  - GOOD = two different-source programs of one behaviour.
  - BAD = two views of one program.
  - NTP = next-token.
  - q = .25 / .5 = the share of pairs that join two related behaviours.
  - [POST-HOC, decided before any encoder result] A transformer took 2 s per step on CPU, so I switched to the conv net. Output size k went from 16 to 8, because there are only 16 training behaviours.
- **Trace encoders [POST-HOC, your request]:**
  - Each program is run on the probes; one item = (input, output, number of function calls).
  - Set encoder (per-item MLP, then mean), 1500 steps.
  - GOOD views = two different programs of one behaviour, each on a different random 20 of the 60 probes.
  - 3303 of 3334 programs reproduce their behaviour on the probes. The 31 e_desc programs that fail outside their input domain are left out.
- 3 seeds for every learned variant.

## 3. T1: meaning, not typing (held-out behaviours; mean [min-max] over 3 seeds)
| encoder | R@1 (a same-behaviour program from another source) | rho (behaviour share of variance) | false-twin confusion (lower is better) |
|---|---|---|---|
| bag of tokens | .375 | .031 | 1.000 |
| text GOOD | **.529** [.510-.542] | **.106** | 1.000 |
| text GOOD q=.25 | .514 | .100 | .999 |
| text GOOD q=.5 | .520 | .112 | 1.000 |
| text BAD (masked copies) | .438 | .044 | 1.000 |
| text next-token | .434 | .020 | 1.000 |
| trace GOOD q=0 | .980 | .982 | .197 [.09-.40] |
| trace GOOD q=.5 | .983 | .994 | .184 [.05-.34] |
| raw probe fingerprint (no learning) | 1.000 | 1.000 | .000 |

## 4. T2: kernel structure
| pair law | pieces | gap at k=8 | related-hit@3 (random .44) |
|---|---|---|---|
| text q=0 | - | 0 | 1.00 |
| text q=.25, planned one-slot relation | several | .010 | .89 |
| text q=.5, planned relation | several | .006 | .94 |
| connected graph [POST-HOC], q=0 / .25 / .5 | 1 (25 behaviours, 58 edges) | 0 / .05 / **.10** | trace: q=0 .72, q=.5 .83 |

- The critique is confirmed: same-behaviour pairs alone give gap 0.
- My planned relation left the graph in pieces, so the gap stayed near 0. To make it one piece I added one HAND-ADDED bridge: two counting tasks count as related.
- Only 6 held-out behaviours have any relative, so related-hit is thin evidence.

## 5. T3: transfer (rank of first good decision, lower is better; 117 decisions)
The guide uses the 5 nearest training tasks by embedding, with the plain facts guide as tie-break. Cells show sort3 rules / strict ("strict" = neighbours may not share the query's behaviour).

| guide | combo mean | 4 desc-rank | dedup | fixed 7 | first proposal good (of 14) |
|---|---|---|---|---|---|
| random | 30.1 | 27.0 | 16.9 | 31.1 | 0.5 |
| plain facts | 4.6 / 7.3 | 7.2 / 12.0 | 41 | 6.7 | 10 |
| bag of tokens | 1.3 | 1.5 | 67 | 25.6 | 8 |
| raw fingerprint | 3.9 / 3.1 | 6.0 / 3.5 | **8** | 2.1 / 7.4 | 9 / 6 |
| text GOOD q=.5 (pre-chosen) | 1.3 | 1.5 | 43 (seeds 17, 56, 56) | 25.0 | 6.7 |
| text BAD | 1.3 | 1.5 | 41.7 | 10.3 | 8.3 |
| text next-token | 1.3 | 1.5 | 39.0 | 15.5 | 7.3 |
| trace q=0 | 4.2 / 3.6 | 6.5 / 4.5 | 47 (seeds 8, 67, 67) | 7.8 / 24.6 | 8.7 / 6.7 |
| trace q=.5 | 4.2 / 4.3 | 6.5 / 4.8 | **8 (seeds 8, 8, 8)** | 2.1 / 12.1 | 9 / 6.7 |

Nearest neighbours I looked at (seed 0):
- For r_desc_mid, bag of tokens, the text JEPA and the trace JEPA all pick the r_asc_mid tasks.
- For dedup:
  - the fingerprint and the trace JEPA pick distinct_asc (right);
  - bag of tokens picks top-3;
  - the text JEPA picks rank-min, at cosine .99. Its space is nearly collapsed.

## 6. T4: multi-round, simulated
The dense labels act as the oracle. Each round reveals only the top 8 + 2 random decisions per new task. Values are the mean over 3 batch orders, rounds 0 to 4.

| guide | combo | dedup |
|---|---|---|
| plain facts | 23.7, 40.3, 25.7, 20.8, 30.9 | 74, 59, 72, 50, 57 |
| raw fingerprint | 31.9, 18.3, 15.7, 16.0, 21.5 | 1, 4.7, 4.7, 5.7, 6.0 |
| text GOOD q=.5 | seed 0: 29.7 → 10.3, 3 falls in a row; seeds 1 and 2: not steady | 1 → 34; 75 → 70; 75 → 69 |
| trace q=.5 (3 seeds alike) | 32.3, 21.3, 11.5, 10.5, 16.2 | 1, 5.3, 6.3, 7.0, 8.0 |

The plain guide reproduces sort3's failure: desc-rank climbs to 40-70, worse than random.

## 7. Pass lines
| line | result |
|---|---|
| P1a GOOD R@1 > BAD and NTP | **PASS** (.529 vs .438 / .434, every seed) |
| P1b GOOD rho > BAD and NTP | **PASS** (.106 vs .044 / .020) |
| P1c GOOD false-twin confusion < BAD and NTP | **FAIL** (all ~1.000) |
| P1d GOOD beats bag of tokens on R@1 AND confusion | **FAIL** (R@1 yes; confusion is 1.0 for both) |
| P2a gap ~0 at q=0 and > .05 at q=.5 | **FAIL** with the planned relation (.006). With the connected graph [POST-HOC, hand bridge]: .10 |
| P2b related-hit q=.5 > q=0 and > random | **FAIL** (.94 vs 1.00; random .44) |
| P3a desc-rank: embedding guide < plain and < random | **PASS by the letter** (1.5 vs 7.2 / 27). Not a JEPA win: bag of tokens also gets 1.5 |
| P3b dedup < random | **FAIL** for text (43 vs 16.9). Trace q=.5 (post-hoc): 8, would pass |
| P3c JEPA beats the bag-of-tokens AND fingerprint guides | **FAIL** (ties bag of tokens; loses to the fingerprint; trace only ties it) |
| P3d first proposal >= plain | **FAIL** (6.7 vs 10) |
| T4 falls in >= 3 rounds in a row | **FAIL**: only 1/3 text seeds and the trace combo curve fall 3 times, then rise; dedup gets worse |

## 8. Cheat audit
- **Held-out tasks are never in any training pair.** This is enforced in enc.py and trace.py. The guide's neighbours are labelled training tasks only. Under sort3 rules these include r_asc_max, which is the same behaviour as r_desc_min; that is why I also report strict mode.
- **Do the probe labels leak the answer?**
  - No decision labels of held-out tasks are used anywhere. Behaviour labels come only from program outputs.
  - But the fingerprint IS the T1 label, so its perfect T1 score is a ceiling, not a result.
  - The trace encoder sees the same outputs, so at best it can re-learn the fingerprint. It did not beat it.
- **Post-hoc changes:**
  - transformer → conv net;
  - k = 16 → 8;
  - held-out widened to the whole r_desc / e_desc family;
  - strict mode added;
  - trace encoders and the connected graph with one hand bridge (your request).
  - Everything except the trace part was decided before any encoder result.
- **Limits:** a tiny world (25 behaviours, 16 for training), tiny probes (values 0..2), short training, and T4 rounds simulated from the dense labels.

## 9. Verdict
The JEPA idea does not close the transfer gap in this lab.
- Training on text with same-behaviour pairs removes a little syntax, but it cannot see tokens that change meaning.
- Execution views carry real meaning, but the learned embedding adds nothing over the raw probe fingerprint.
- Related pairs bought only stability: the trace guide found dedup in 3/3 seeds with q=.5, against 1/3 with q=0.

The best guide for new tasks is simple: run the program on probes, find the nearest known behaviour, and reuse its good decisions. With dense labels, the plain facts guide is much better than sort3 showed.

## 10. Next steps [PROPOSAL]
1. Give the guide the raw probe fingerprint as its task input now. It is simplest and best.
2. Grow the world first (many more behaviours, for example from concept-ladder compositions), then retest the JEPA. With 25 behaviours, a learned embedding has nothing to add.
3. Test a learned trace embedding where the exact fingerprint fails: partial programs, timeouts, or different probe sets per task.
4. Train guides on dense or cheap labels, not only on their own tries. Own tries alone are what broke sort3's rank tasks.

## Files (in C:\Users\ilver\Desktop\AI\fork_az\guided\jepa1c\)
- PASS_LINES.md (pass lines plus a timestamped post-hoc addendum).
- `lab\` new code: corpus.py, enc.py, ana.py, t3.py, t4.py, t4sum.py, trace.py, agg.py, label_pool.py, runall.sh, runtr.sh. The rest are copies of sort3.
- `lab\res\` key files:
  - corpus.json, pool_dense.json (new dense labels for 38 pool tasks × 117 decisions);
  - traces.json;
  - emb_* / meta_* (text encoders), temb_* / tmeta_* (trace encoders);
  - t12.json, t3.json, trace_eval.json, t4_base.json, t4_goodq50_*.json, t4_tq50_*.json, and logs.
