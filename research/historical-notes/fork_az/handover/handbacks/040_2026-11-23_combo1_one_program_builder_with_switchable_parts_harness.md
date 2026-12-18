time: 2026-11-23T18:28:31.414Z
source: agent-a9071dd21ed2e9c23.jsonl
(helper output, saved verbatim; not owner text)

# combo1: one program builder with switchable parts (harness, smoke checks, first library signal)

## Summary
1. The harness is built in toyworld/combo1/. One runner (run.ts) takes a config file that switches each part on or off. It prints the standard row for each program: built / WRONG / can't + reason / checks / ms.
2. The benchmark is 4 fixed lists of 40 programs each: 3-11, 12-25, 26-40, 41-60. All 40 per bucket are copied into bench/. 41-60 is filled with fresh programs (data1's generator, seeds 31003/31004, never trained on).
3. Parts and flags: draft (top / sketch), review (rounds, fix), library, bottom-up, value score (ph / learned), questions (q3 / fix2 / fix2+edge).
4. The library is learned by me from the 16 TRAIN shards only (Stitch-style frequent subtrees, top 120, about 4 s). Programs from the test shards or the benchmark are never read. A library piece works two ways: closed pieces enter the bank, and a piece with one open slot becomes a multi-level move. Each level of that move is kernel-checked.
5. Grid runner (grid.ts), factorial config maker (mkfactorial.ts), and summary maker with main effects and pairwise interactions (summ.ts) all work. They were tested with 1 process only (CPU rule). N>1 uses the same queue code and was NOT run.
6. Smoke: every flag changes behaviour (counters differ from base). 0 WRONG in all 18 smoke runs and in all library runs. The one WRONG is the `scale1` config, with the old q3 questions (details in the pass-line list).
7. Library signal on 10 big programs (26-40): base built 2, lib built 1, 0 WRONG on both. NO signal. Library moves were used (libSolved 24, bankSolved 118) but built nothing extra.
8. Extra look on 40 programs of size 12-25: base 14, lib 16, 0 WRONG on both. +2 of 40 is inside the noise (about +-3). Not a signal either.
9. Baseline check on the same 10 big programs: `scale1` config built 2 (scale1 W2D3 built 1 on them) and has 1 WRONG. `base` (fix2 questions) built 2 with 0 WRONG.
10. No big runs were done. The grid on the full benchmark is still to do when CPU is free. Nothing here says which combination is better.

## Pass lines (PASS_LINES.md was written before the final smoke runs)
- H1 FAIL as written. Built 2 vs scale1's 1 (inside +-2), but the `scale1` config has 1 WRONG: the known "\u0000" edge on test_1-25. The same program is right with fix2 questions (`base`).
- H2 PASS. 0 WRONG in all 9 configs x 2 benches and in all library and signal runs of the 9 configs.
- H3 PASS for all parts:
  - lib: moves on 6 of 12 b2 wishes, 16 passed the kernel check, libSolved above 0.
  - bu: bankSolved above 0 while base has 0.
  - rev: reviewK is 8 in 4 of 6 programs.
  - sketch: draft-only has different checks and ms from top-first.
  - sketch_rev: 8 and 70 review rounds in the smoke runs.
  - val and val_learned: checks differ from base.
  - edge: extraQ 6342 vs 5095.
- H4 NOT PASSED as written (it says 2 processes). It was run with 1 process only. The 4-config factorial built all result files, and the table and interaction tables printed.
- H5 PASS.
- H6 FAIL (a measurement). Lib built 1 vs base 2 on 10 big programs: no signal.
- H7 PASS. The four lists hold 40 programs each, with sizes 3-11, 12-24, 26-39, 41-58.
- Verdict by my own rule: the harness "works" only if H1 and H4 also pass. They do not as written, so I am not calling it fully passed. All parts work as written; what fails is the H1 zero-WRONG clause on the `scale1` (q3) config and the H4 two-process run.

## Flags (one config file in configs/*.json; examples base, lib, bu, rev, sketch, sketch_rev, val, val_learned, edge, scale1)
- "draft": "top" | "sketch". Sketch is a snapshot of diffuse1's sketch+review code (plug/diffuse_snapshot.ts, ported to my copy of the builder as sketch.ts).
- "review": {"rounds": n, "fix": m}. 0 rounds = off.
  - top-first: the draft is k=1 with 40% of the same time and check budget. Each round re-opens the first m failed wishes (top-down) with a bigger k (2, 4, 8, 16). Solved parts are kept.
  - sketch: n caps the diffuse1 fix rounds, m is the number of fixes per round.
- "library": {"on": true, "n": 120, "pos": 1}. pos is the place of the library moves among the ideas.
- "bottomup": true. A deeper bank of up to 11 nodes, deduped by values on the wish rows, plus whole-wish bank match.
- "value": "off" | "ph" | "learned". ph is my placeholder from the size head only. learned is bigwish1's value1.json snapshot (plug/value1.json) and only fits model W2D3.
- "questions": "q3" (scale1 exactly) | "fix2" (adds core1_fix2 Q4 questions) | "edge" | "fix2+edge". Edge reads edge1/edgegen.ts live.
- "cache": true | false. A speed-only cache for model outputs. `scale1` has it off, all others have it on.
- Other fields: "ms" (20000), "budget" (1500), "ks" ([1,2,4]), "model" (default scale1 W2D3), "flags" (0/1 per letter, used by summ.ts for interactions).
- Judge and WRONG are exactly scale1's (2,000 fresh random inputs + judge edge set). I also record `right3`, the core1_fix2 judge3 set, as extra info.

## How to run a grid
- `cd toyworld/combo1; export NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules`
- Make the factorial: `node mkfactorial.ts lbr LBR`. Letters: D sketch, R review, L library, B bottom-up, V value ph, Q edge questions. It writes configs/f_lbr_*.json and grids/lbr.txt.
- Run: `node grid.ts lbr 4 b1,b2,b3,b4 40 [tag]` (N processes, one job = config x bench, skips finished result files).
- Table: `node summ.ts lbr [tag]`.
  - The table has built / right / WRONG / can't by reason / checks / ms per config and bucket.
  - It also gives the main effect of each part per bucket and pooled, and an interaction table: effect of X when Y is off, when Y is on, and the difference. A difference under 5 points is called "within noise". That threshold assumes 40 programs per cell; with fewer the label means little.
- Single run: `node run.ts <config> <b1..b4> <shard> <nshards> [per] [tag]`; `ONLY=<name>` runs one program. Library: `node lib.ts plug/lib120.json 120 4 14`.

## Smoke results (6 programs each of b1 and b2, MS=8000, 1 process; built of 6, WRONG 0 everywhere)
| config | b1 | b2 |
|---|---|---|
| base | 4 | 2 |
| lib | 5 | 3 |
| bu | 5 | 2 |
| rev | 5 | 2 |
| sketch (draft only) | 4 | 2 |
| sketch_rev | 5 | 2 |
| val | 4 | 2 |
| val_learned | 4 | 1 |
| edge | 4 | 2 |
- These samples are far too small to rank anything. They only show each part runs and changes the numbers.
- Draft-only sketch is much faster: ms 300 vs 1616 on b1 and 617 vs 4885 on b2.
- After the base smoke I fixed a bug: the library piece placeholders (`$0`) were not replaced when a library piece was built. It was found because the first lib smoke crashed, and was fixed before the lib smoke runs reported here.

## Library signal
- 10 big programs (b3, size 26-40, standard MS 20000, BUDGET 1500, 1 process):

| config | built | WRONG | can't |
|---|---|---|---|
| base | 2 | 0 | out of time 3, too deep 1, no legal move 4 |
| lib | 1 | 0 | no legal move 6, too deep 3 |

  - lib is slower: 18.7 s vs 14.5 s per program.
  - Verdict: no signal on 10 programs. The sample is tiny (base itself built 2).
- Extra, 40 programs of 12-25 (b2): base 14, lib 16, 0 WRONG on both, ms 10259 vs 10694. +2 is inside the noise. No signal.
- The library is learned from data1's own generator, so its top pieces mostly reflect that generator's habits (a record with a literal " " or "-" field, `lget(l,2,"")`). With real code they may differ.

## Limits
- No grid was run on the full benchmark (CPU was full). The 41-60 bucket was never run at all, only built.
- The 40 programs per bucket are fixed. At 40 programs, one program is 2.5 points and the noise is about +-3 programs.
- b1, b2 and b4 are diffuse1's fresh files (never trained on, but diffuse1 also uses them). b3 is the same 40 data1 test programs as scale1.
- `libSolved` and `bankSolved` count solved moves seen in any branch, not only moves in the final program.
- The bottom-up flag and the library flag both turn on whole-wish bank match. Part of what "bu" shows (bankSolved) is that shared bank match, and the bank match uses the base bank pieces. Whether bu's deeper bank adds anything beyond that was not measured separately.
- My review design for top-first is new and untested at scale.
- The sketch part is a snapshot of diffuse1's code as of today. If diffuse1 changes, re-copy it from diffuse1/diffuse.ts. The learned value is a snapshot of bigwish1's value1.json and was not re-checked.
- Review in sketch mode with rounds=0 means the draft only, with no fixes.
- WRONG with q3 questions: the `scale1` config gets the known "\u0000" case (b3 test_1-25). fix2 removes it on the 10 programs seen. That is one program, not a proof.
- `cache` is on in all configs except `scale1`. It only speeds the model passes up, but within a 20 s cap a faster run can build more.
- None of my processes are running now (all background jobs finished; nothing left to kill).

## Files (all new, in C:/Users/ilver/Desktop/AI/toyworld/combo1/)
- Code: gen.ts (copy of split1/gen.ts plus the switches), model.ts, sketch.ts, lib.ts, run.ts, grid.ts, mkfactorial.ts, summ.ts, cmp.ts, mkbench.ts, dbg2.ts (library move check), smoke.sh, signal.sh, signal2.sh.
- Data and docs: PASS_LINES.md, bench/b1..b4.json, configs/*.json, grids/, plug/ (lib120.json, value1.json, diffuse_snapshot.ts), results/, smoke/.
- Nothing outside combo1/ was edited.
