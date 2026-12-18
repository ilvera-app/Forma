time: 2026-11-25T06:40:40.616Z
source: agent-a3e74f0617eda4e3e.jsonl
(helper output, saved verbatim; not owner text)

E152-E153 done. Results are in model/innov/e152/ and LOG.md has lines E152, E153, E153b, E153c, E153d and E153e. I stopped before E154 (helper columns), so that idea is untested.

**E152 (open concepts, layer 15, STEP=4):** the baseline stack gives 246 right of 274 roots, WRONG 0. It leaves 28 distinct open concepts. In plain words:
- About 12 are numbers with float or edge quirks (x-0.5, 6*x, piecewise, NaN/Infinity rows).
- 7 have only 2 distinct values and the decoder never found the test, for example "4, but NaN when both strings are a space".
- 6 are constant lists or records, or a list of the form [2,2,1,computed]. The decoder has no list or record literals.
- 4 depend on the string or its characters (index of a character, empty if the first char is '-').
- The tables are in e152/out/a15.cut. Tools: e152/show.py, show2.py, cls.py.

**E153 (new exact leaf, env XDL=1):**
- It is a new server step, `tryXleaf` in ts/srv5.ts (srv4.ts has the first version), called from diff14.py after the hard sweep on every still-open concept.
- A leaf is a constant literal, a copy of an input, or an affine form. Conditions are tests on input features. List and record outputs are split per position. Everything is exact on all table rows, then the old own check runs as before.
- Layer 15: 246 -> 251 (E153) -> 253 right of 274 with the clean-threshold and more-features version (E153c), WRONG 0.
- long100 STEP=2 (4 projects): 349 -> 358 right of 400, WRONG 0 (94/97/95/72, was 91/94/89/75).
- XCLEAN=1 keeps thresholds to integers and halves. In E153b a float threshold like 0.00201 had passed the own check.

**Open problem:** project s416 went from 75 to 72 right. 13 roots are built but fail the own check, so they stay unclaimed and WRONG stays 0. I did not find the cause. My isolation run (E153e) picked a different project, so it proves nothing.

**Top 3:**
1. XDL leaf, in e152/ts/srv5.ts and the diff14.py hook: +7 on layer 15 and +9 on long100, WRONG 0, no extra decoder cost.
2. Constant list and record literals, and lists with a constant prefix, are a cheap class. They fix 6 of the 28 open concepts and should be kept even if the decision lists are dropped.
3. Next step to try: keep an xleaf result only if it survives the counterexample round, otherwise drop it back to open. This should fix s416 and then allow a wider feature set (E154 helper columns).

**Run notes:**
- Run scripts: l15x5.sh (layer 15 and long100) and fl5.sh (srv5 variant of fl.sh).
- I kept to one process at a time and ran only the Python and node processes my own runs started, as a background job. No other folder was edited.
