# BD3: scaling real-bug mining (interim, run continues)
Saved by main. Workers confirmed alive (2 x run_bd3.py). bugs.jsonl 617 verified rows at hand-back.
1100 repos auto-picked from npm (>=6.5M downloads/week, GitHub, tests; bd2 + e2e libs excluded).
Yield fix (same 30 repos): clean 64 -> 119 in less time (install fallback, per-test mode, TZ, runners).
After 133 repos: 617 verified, 530 strict, 396 clean (train 348 / dev 17 / test 31, split by repo). ~3 clean/repo -> ~3300 expected at 1100 (guess).
Hand check 20 (subject + diff only): 18 real fixes, 2 borderline, 0 features.
~27 repos/hour, ~36 h left. Resume/stop: bd3/out/RESUME.md.
