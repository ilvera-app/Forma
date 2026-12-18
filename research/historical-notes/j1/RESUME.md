# J1 resume
DROPPED 2026-12-06 (see REPORT.md). Nothing is running. work/, envs/, npmcache/ were deleted (rebuild with judge.py prep).
data/ (examples, nets, judge cache, results) and repos/ are kept.
Order if rebuilt: load.py -> static.py -> history.py k 2 -> lib.py -> mk.py vocab -> mk.py ex k 2 -> exp.py train sup|shuf seed epochs
judge.py prep|cov|run ; run.py gen|judge|score|practice (practice never run, untested code).
Note: data/net_sup_0.pt = early R0 copy, net_sup_full.pt = full R0, net_shuf_0.pt = net_shuf_full.pt = full SHUF. data/early/ = early examples.
