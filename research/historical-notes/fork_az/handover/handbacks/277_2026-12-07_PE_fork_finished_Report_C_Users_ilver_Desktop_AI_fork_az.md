time: 2026-12-07T17:02:15.959Z
source: agent-acc6ac3e1aa38f18b.jsonl
(helper output, saved verbatim; not owner text)

PE fork finished. Report: C:\Users\ilver\Desktop\AI\fork_az\pe\REPORT.md (code blkenum.c, pelib.py, driver.py; pass lines written first in PASS_LINES.md; raw results res_*.json). Nothing under taste/t2 or work was changed. No processes left running. Disk use is 368 KB.

What I built: a search engine with "blocks", which are small patterns that reuse one sub-result (x&-x, x^(x>>1)). A block costs its inner op count, so using it is real DAG sharing. Blocks are learned from the engine's own solved set, 24 programs from t2 that survive the stricter judge. There is also a chain phase that applies blocks repeatedly to stored small parts, then checks against leaves. The judge runs under both saturating and x86-masked shifts: exhaustive at 8 bit, random+boundary at 16/32/64 for width-generic tasks. It rejects 6 of t2's "found" programs (abs, sign, ispow2, sdiv2, eq, times7), and also selnz at 5 ops, as shift/width artefacts.

Pass-line table (unreachable set = 10 tasks):
- PE-a (L solves >= 2, more than N and more than R mean + 2 sd): PASS at round 2 only.
  - N (no blocks) solved 0 of 10.
  - L (learned blocks) solved 1 in round 1 (invgray), 2 in round 2 (invgray, parity), 2 in round 3.
  - R (random blocks, 3 seeds) solved 1,0,0 in round 1 and 0,0,0 in round 2.
  - Round 1 is not a pass: 1 against 0.33 + 0.94.
  - Control sample is small: 3 seeds, 2 rounds.
- PE-a oracle H (textbook blocks, upper bound, not counted): 1 solved in the final run (invgray). An earlier exploratory run with bigger caps found invgray, parity and flp2.
- PE-b early kill: not triggered. L has 2 after round 2 and R has 0.
- PE-c learned blocks are nameable: PASS. Examples: x&-x, x|-x, x|(x-1), x^(x-1), x^(x>>1), (x+1)&~x.
- PE-d better than textbook: NO CLAIM. invgray cost 6 equals the textbook DAG cost 6, and parity cost 7 equals the textbook 7.
- PE-e latency table (mul 3, slt/sltu 2): NO CLAIM. 25 tasks run. Every valid program ties the textbook. The cheaper-looking ones (iszero, eq, abs, sign) fail the masked-shift judge.

Honest caveats:
- Both solved programs are correct at 8 bit only. They use fixed shifts 1,2,4 and do not generalise to 16/32/64, so this is not a general result.
- popc, rev, clp2, flp2, absdu, clamp, med3 and selnz stay unsolved.
- Full exhaustive DAG enumeration (idea 1) was not done as its own search. Sharing comes only from blocks and the chain phase.
- The ternary level-4 search is partial, so its negatives mean only "not found within budget".
- One random-block draw (R1 round 1) also solved parity with an odd mul program, so the control is noisy.
- Caps and budgets differ from t2: 300M candidates for the 8-bit unary and 2-input groups, 100M for ternary, about 2.2-2.6M stored items. I used 2 processes at about 1 GB each.

Verdict: learned blocks from the engine's own solved set broke the wall for 2 of 10 hard tasks, at 8 bit only and at textbook cost. They beat random blocks at round 2. No new or cheaper algorithm was found.

Best next ideas:
1. Make blocks width-generic by turning shift amounts into slots.
2. Score blocks by how many new behaviours they unlock, not by how often they occur.
3. Run real DAG enumeration at 3-4 ops, then hunt for cheaper-than-textbook on tasks where the textbook cost is not tiny.

Drop the line if 10 random seeds per round reproduce invgray and parity, or if width-generic blocks find nothing beyond them.
