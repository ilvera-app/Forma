# LM1: language model as teacher (2026-11-25) -- NOT finished
(Written by a helper agent; saved by the main session.)
## Summary
1. A small local code model (Qwen2.5-Coder-1.5B, CPU) runs; its JS is translated into our core language.
2. Teacher result: 0 programs kept (0 of 24 items with output): 35 of 53 samples failed translation (regex, helpers, loops our language lacks), 7 outside vocabulary, 12 did not fit the rows.
3. Distillation test NOT run (no kept programs): inconclusive, not a pass.
4. The CPU was at 99% from other jobs: 3-5.6 tokens/s, too slow to teach many items.
5. Lesson: our LANGUAGE (no regex, few literals) blocks the teacher more than the teacher's size.
Files: lm1/ (teach.py, ts/js2core.cjs, models/, bin/).
