# JEPA1 pass lines (written 09:48, BEFORE any encoder run)

Lab: sort3 tasks (generated families g_, h_, pool r_asc / e_asc, held suite, combo r_desc / e_desc).
Behaviour = the output fingerprint of a task's slow start program on a fixed set of probe inputs.
Tasks whose start programs share a fingerprint are ONE behaviour (merged). Held-out behaviours =
every behaviour that contains a combo task (r_desc_*, e_desc_*) or dedup. All tasks in those behaviours
are removed from every encoder training pair.

Encoders: same size (token embedding + 2-layer transformer, d=64, out k=16), same steps, same batch, 3 seeds.
Variants: GOOD (pairs = two different correct programs of one behaviour), BAD (two trims/masks of one program),
NTP (next-token), GOOD+REL q=0.25 / 0.5 (a fraction q of pairs join two RELATED behaviours: spec parameters differ in one place).
Baselines: BOW (bag of tokens, tf-idf), FP (probe fingerprint; this IS the label, a cheat ceiling).

## T1 meaning not typing (held-out behaviours, mean of 3 seeds)
- P1a: GOOD R@1 > BAD R@1 and > NTP R@1 (every seed of GOOD above the mean of the others).
- P1b: GOOD rho (between-behaviour share of embedding variance) > BAD and > NTP.
- P1c: GOOD false-twin confusion < BAD and < NTP.
- P1d: GOOD beats BOW on R@1 AND on confusion. If not: the JEPA adds nothing over counting tokens.
## T2 kernel structure
- P2a: the pair kernel for q=0 has gap ~0 at k (identity); q=0.5 has gap > 0.05 at k=16.
- P2b: related-hit@3 on held-out behaviours (a top-3 nearest TRAINING behaviour is one-step related) is higher for q=0.5 than q=0, and above the random rate.
## T3 transfer (sort3 gap 4 measure, combo set + fixed set, 117 decisions)
Guide = rank decisions by the mean success of k=5 nearest TRAINING tasks (by start-program embedding), tie-break by the plain facts guide.
Pre-chosen main variant: GOOD q=0.5.
- P3a: on the 4 descending-rank tasks, mean rank of first good decision: embedding guide < plain facts guide, and < random.
- P3b: dedup: embedding guide rank of first good < random expected rank.
- P3c: embedding guide (JEPA) better than the same kNN guide with BOW and with FP. If not: JEPA adds nothing.
- P3d: first-proposal success on combo+fixed >= plain facts guide.
## T4 (if time) multi-round compounding: rank of first good falls in >= 3 successive rounds.

## Addendum (after building the corpus, BEFORE any encoder run; real time 09:49) [POST-HOC to the lines above]
- Held-out = every behaviour containing ANY r_desc_* / e_desc_* task (sort3's whole combo family) or dedup.
- The corpus has only ~17 training behaviours, so the output size k is set to 8 (not 16); P2a gap is measured at k=8.
- Found by the fingerprint: several "held-out combinations" are the SAME behaviour as training tasks
  (r_desc_min = r_asc_max = top-1 desc; r_desc_max = r_asc_min = top-1 asc; e_desc_X = e_asc_X, only the input domain differs).
  Those whole behaviours are removed from encoder training. T3 is reported twice: sort3 protocol, and STRICT (guide neighbours
  may not share the query's behaviour).
