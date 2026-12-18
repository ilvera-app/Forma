time: 2026-12-06T04:57:00.690Z
source: agent-afcf570fb0cd13706.jsonl
(helper output, saved verbatim; not owner text)

N3-B is finished. More memory helps, but the gain slows. Repair does not work (FAIL).

The full report is C:\Users\ilver\Desktop\AI\night3\b\REPORT.md. The pass lines, written first, are in PASS_LINES.md in the same folder. The setup was strict from the start: same 240 targets, 20 examples, same rebuilt rule. Relatives (same author, same repo owner, shared dependencies) were removed from memory before any run.

**Growth curve (only the best-single-piece method; the glue-search method was not run at 600 or 1,200).**
- Best single piece rebuilt 11.9% at 300 pieces, 17.5% at 600, 23.1% at 1,200 and 25.8% at full memory. Each point is the mean of 20 random memory subsets, except full memory, which is one run.
- Full minus 600 is +8.4 points, 95% range 4.8 to 11.9. Line G1 passes.
- Each doubling gave about +5.6, +5.6, then about +2.7, so it is slowing.
- Line G2 was not measured as written. The glue-search runs at 600 and 1,200 were too slow on the shared machine, so I stopped them. The weaker form (best piece plus repair) went 37, 56, 61 of 240 at 600, 1,200 and full memory.

**Strict numbers at full memory (240 targets).** The best single piece rebuilt 64 and the N2-B glue search (BUILD) rebuilt 72 (30.0%). Random chains rebuilt 59. Strict removal cost about 1 point against N2-B's 31.2%.

**Repair (fail).**
- It adds 2 targets of 240 beyond finding and glue search. The pass line needed 12 (line R1).
- The early kill line (60 targets, at most 1 gain) was hit, so I stopped repair work there. The full run was cheap, so I finished it anyway.
- The controls: repair from random pieces rebuilt 0 of those targets, and repair with shuffled outputs rebuilt 0.
- At memory 600, repair from random pieces did better than from the nearest pieces (6 vs 3), so closeness plays no useful role.
- Hand check of the 2 successes: both are real small edits, each fixing one character of its cousin. regexp-quote is escape-string-regexp with "\x2d" turned back into "-", and the reverse for the other. They are each other's cousins from different authors, so this is "copy the cousin and fix one character", not new building.
- I rejected two other repair-only hits by hand: unescapeHtml (a piece already fit all 20 examples) and String trim (my own edit list contains "trim", a hidden copy).
- Reason it is weak: 28 targets have a piece that already fits all 20 examples but is wrong elsewhere, so the examples show no gap to learn from. Of the 150 targets where nothing fits all 20, only 39 have a best piece right on 80% or more of unseen inputs, and only 11 have one fitting 18 or 19 examples.

**Proposal (labelled; it breaks the 20-example rule).** Asking the target 3 more questions, chosen where the pieces that fit all examples disagree, takes the best-piece rebuilt count from 60 to 66 of 240 (27.5%). More questions add nothing. I did not test learning which edit kinds fix which gaps, because repair found too little to learn from.

**Caveats.**
- Counts differ by a few targets (for example 62 vs 64 vs 59 for the best single piece) between the stored-output script and the sandbox runs. That comes from tie rules and about 40 functions that behave differently in the shared sandbox process.
- 13 repair targets first crashed on a bug of mine (an object's own toString threw). I fixed it, reran, and all 240 finished.
- The hand check is my own reading.
- No leftover processes of mine remain. The sandbox rules were kept (node --permission, no writes or child processes, cleared environment). Nothing was deleted, and disk use in night3\b is 117 MB.
