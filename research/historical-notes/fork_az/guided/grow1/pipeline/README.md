# GROW1 pipeline (how to run)
1. Snapshot the G2 store into a hash matrix (read only on G2, ~6 min, writes prep.json/H.npy here): `python -B ../prep_grow1.py`
2. Run: `python -B grow_pipeline.py --set T1 --picker twin+vote --size all`
   Other sizes: 1200 2400 5000 10000. Other pickers: find vote twin adapt twin+adapt+vote. T2 = second frozen set (other-repo targets).
3. Growth table, marginals, fits: `python -B ../final_analysis.py` (writes ../results.md). Add more sizes by running more `harness.cached(...)` calls (see ../run_rest.py).
Best config found: twin+vote (shortest-wins replaced by: ask the judge 3 inputs where tied pieces disagree most, then consensus). Uses 3 extra judge questions beyond the 20 examples; `adapt` keeps the 20-question budget.
Safety: stored outputs only; no code is executed here (the pieces were executed earlier by G2 under node --permission).
