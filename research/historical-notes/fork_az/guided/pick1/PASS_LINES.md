# PICK1 pass lines (written BEFORE any number, 2026-12-08)
Data: grow1 harness (own copy of stored outputs, nothing executed). T1 and T2 = 240 strict held-out targets each. Sizes: 5k and all (12.3k); 2.4k and 10k if cheap.
Tied set = pieces with the best fit to the 20 examples (the harness rule), shortest 300 kept. Contested target = tied set has >=1 piece that rebuilds and >=1 that does not (only there can a picker matter; other targets give the same result for every picker).
Oracle gap = oracle% minus twin+vote% (oracle = any allowed piece in memory rebuilds). Paired bootstrap over libraries, 2000 resamples.
Arms: random tie-break (control), shortest (find), vote, twin+vote (baseline = grow1 best), embedding arms (UniXcoder first): centrality, class coherence (false-friend), prior from other targets' confirmed picks (leave-library-out), and combos on top of twin+vote. Controls: shuffled embeddings (same arm, vectors permuted among pieces), random tie-break.
MAIN PASS: best embedding arm (one chosen on T1 only, declared by the arm list, not by T2) closes >= 25% of the (oracle - twin+vote) gap on T1 at 'all', i.e. gain over twin+vote >= 0.25*gap points, paired 95% interval lower end > 0, AND on T2 at 'all' the gain over twin+vote is >= 0 (no loss: interval lower end > -1.0 points and point estimate >= 0).
SECOND: same at 5k.
CONTROL LINE: shuffled-embedding version must NOT pass (its gain interval must include 0); if it also passes, the result is not credited to meaning.
Prior arms using other targets' labels are leave-one-library-out; arms with a learned model (LR) are leave-library-out CV. Hand check: 20 changed picks (twin+vote vs best arm), count better / worse / same-behaviour.
Qwen3-Embedding only if UniXcoder arm gets a positive gain on T1 (point > +0.5 points).
Anything not run: NOT RUN, no number.
