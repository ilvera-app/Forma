time: 2026-12-06T06:42:11.521Z
source: agent-a6faa9940a2fda967.jsonl
(helper output, saved verbatim; not owner text)

N6 round 2 is done, and the one test I ran failed its first early-kill line. Report: C:\Users\ilver\Desktop\AI\night6\REPORT.md.

- **Ideas:** 12 new concept-level ideas are in night6/IDEAS.md. All are proposals. They cover:
  - code-to-behaviour prediction
  - small functions first
  - trace twins
  - tested laws
  - an odd-one-out judge
  - 30 smart probes
  - a concept saturation curve
  - cousin-function differences as the repair vocabulary
  - copy removal
  - step counts
  - a probe game
  - slice memory
- **Novelty check (1 web search, shallow):** learning code to behaviour or run traces is already known at LLM scale (TRACED, CodeExecutor, Meta CWM). Our tiny CPU version is not new to the world. It is untested here.
- **Chosen tests:** T1 predicts a behaviour profile from code and uses it as the meaning vector. T2 trains on small functions first. Pass lines were written first, in night6/PASS_LINES.md. Both reuse the saved night2/a data: 6,845 functions and the same 183 test questions with the same candidates.
- **T1 result: FAIL at the early-kill line.** The kill line was REAL MRR below 0.20, where REAL is the ceiling: the true profile of which of the 1,262 probes give a useful answer. It scored 0.036. Raw outputs score 0.346 and words 0.329. The label is too coarse to carry meaning, so even a perfect predictor of it cannot find twins. Nothing else was run.
- **T2:** not tested. It is not a pass and not a fail. I did no hand-check because no hits were run.
- **Safety:** no third-party code ran, no downloads, and no processes were left running. I did not touch e2e/, pv4/ or Ilvera OS.
- **Next cheap ideas (my view, untested):** tested laws as the meaning vector, cousin-function differences as a repair vocabulary, 30 smart probes, and the saturation curve. All four are cheap or reuse real running, and none guesses from code.

Files are in C:\Users\ilver\Desktop\AI\night6: REPORT.md, IDEAS.md, PASS_LINES.md and t1.py (run it from night2/a).
