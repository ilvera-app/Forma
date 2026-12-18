time: 2026-12-06T21:23:37.438Z
source: agent-aec031458d90e7710.jsonl
(helper output, saved verbatim; not owner text)

T5 is finished. Both tests FAIL their pass lines. Real data was too thin to decide either one, so the ideas are not killed. Everything is in fork_az/taste/t5/. Open REPORT.md first; the pass lines are in PASS_LINES.md and were written before any result. fork_az/work is untouched (boolenum.c is a copy).

**Ideas.** REPORT.md has 14 ideas in a table: name, one-line meaning, "exists already?", and the cheapest decisive test. Examples are a question-asker, a near-twin critic, mutation-smoothness taste, a library that grows by compression, and a taste prior learned from survivors. Most single ideas already exist in the literature. The only possibly new part is one exact world where intent is a set of programs, taste is a prior learned from what survives, and both are measured without human labels. My tests did not show that glue works.

**Web check.** I used search results only and did not open full papers. They covered DreamCoder, Stitch and LILO for library learning, AlphaDev (correctness plus measured speed as the reward), Synquid and resource-guided synthesis, and POET with its minimal criterion. I listed version spaces, Angluin queries, design by contract, Daikon, MDL/Solomonoff and CEGIS as from memory, not searched.

**Real data.** I re-ran 853 packages (2,826 number functions) on x=0..63 under node --permission with no write, child-process or network access. I turned the outputs into 6-bit truth tables; the exact world is every function of size 10 or less (331,590 words).
- 781 functions gave numbers, but only 59 distinct usable real tables came out of them.
- Only 24 of those 59 lie inside the size-10 world. The other 35 are bigger than size 10, so this set cannot test them.
- A wider table definition, chosen after seeing the numbers, gave 242 tables, 69 of them in the world. That is still below the pass lines.

**Test A: ask the best question.**

| Line | Needed | Got | Result |
|---|---|---|---|
| A0 (enough real targets) | at least 100 in the world | 24 | FAIL |
| A1 (greedy split vs random questions) | ratio 0.70 or lower | 0.513 | the number passes, but size-matched random targets give 0.551 |
| A2 (every real target in 24 questions or fewer) | 24 or fewer | max 34 | FAIL |
| A3 (shortest consistent program equals target after 8 random rows) | real at least 10 points above control | 22.1% vs 17.6%, +4.5 points | FAIL |

- A1 is only information arithmetic, not a property of real intent.
- The A3 gap is inside noise with 24 targets.
- Asking in row order needed about 56 rows, against about 23 for the best question each time.

**Test B: library learned by compression vs random library.**
- B0 needs at least 300 real tables and I have 59, so it is a FAIL and the test was not run.
- The pass line itself cannot run: a size-9 budget with 12 library leaves stores 4.6M words by size 8 and hits my memory cap. The fix is a proposal: budget 7-8, 6 library words, or a top-down search.
- There is no result for or against ideas 9-11 (library as language, taste prior from survivors, royalty taste).

**Verdict.** Not decided: both tests failed on too little real data, not on a bad idea.

**3 best next ideas**
1. The near-twin critic (idea 12). For a program, find the shortest program that differs on the fewest rows. This says "same yet different, and what the difference is". It is exact, needs no real data, and takes about a day.
2. Mutation-smoothness and cost-cell taste signals (ideas 13 and 5). They are pure engine runs, and the check is whether they pick different winners than plain size.
3. Build far more real tables, then rerun test A on the size-12 set (3.9M words) and test B at a smaller budget. Possible sources are 2-3 numeric arguments, or string predicates with 6 simple features.

**Drop this line if** a few thousand real tables still give near-zero predictability gain and the learned library is no better than a random one. Also drop it if every taste signal on real data just equals program length.

Files are in C:\Users\ilver\Desktop\AI\fork_az\taste\t5\:
- REPORT.md
- PASS_LINES.md
- testA.py
- build_real.py
- build_wide.py
- libenum.c
- runprobe.py
- probe.js
- real.json
- real_wide.json

Everything there is under 1 MB; I deleted the scratch binaries. No stray processes of mine are left.
