# RF1: reason first (facts), then build (2026-11-25)
(Written by a helper agent; saved by the main session.)

## Summary
1. 290 language-free fact templates + checker + learned fact proposer + fact-conditioned decoder + fact-guided search (input mask, if-cut).
2. Fact reasoning itself WORKS: proposed + checked facts precision 0.934 / recall 0.880 (real tables 0.976 / 0.935).
3. But facts barely help the BUILD: proxy +2.0 points (line +3: FAIL); loop totals 719 vs 714 of 816 roots (inside noise); WRONG 0 in all 6 runs.
4. The one-shot decoder cannot turn facts into programs: confirms the core is the bottleneck, not the knowledge.
5. Not built: idempotent / round trip / undoes-f (need running the function on new inputs).
6. Nets here are small (H512, 37k items); not the F1 big net (real items lack stored rows).
Files: rf1/ (facts.py, propose.py, train_rf1.py, rfsearch.py, loopc/).
