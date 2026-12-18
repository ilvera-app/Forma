# LC1: concretisation layers: request -> blurry -> sharp -> checked (2026-11-27)
(Written by a helper agent; saved by the main session.)
## Summary
1. 408 requests over the 20 libraries (354 clear, 54 ambiguous), gold at 4 levels (kind+scope / functions / intent facts / checked statements).
2. Held-out libraries: functions given the kind 0.94-0.95 exact; facts given the functions 0.92; end to end functions 0.85-0.88, checked statements F1 0.79-0.84: all beat word overlap and name matching.
3. 0 false "keep" statements (nothing the project violates was promised kept).
4. FAILS: "keep" claimed on things the user asked to CHANGE in 5-8% of requests (line 3%); question options contain 2+ correct readings only 12-23% (line 70%); plain bag-of-words beats the encoder on request kind.
5. The encoder adds ~1 point at the function level and 0 at the fact level: most of the gain is the project graph + structure, not the language model.
6. Limits: requests written by one AI author, not real users; v2 tuned after seeing v1.
Files: lc1/ (data/requests.json, levels.py, run_cv.py, out/).
