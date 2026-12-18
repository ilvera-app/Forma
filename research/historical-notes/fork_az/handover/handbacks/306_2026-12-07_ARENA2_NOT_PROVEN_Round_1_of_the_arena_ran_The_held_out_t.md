time: 2026-12-07T23:50:57.549Z
source: agent-a5f31708ed26f8003.jsonl
(helper output, saved verbatim; not owner text)

ARENA2: NOT PROVEN. Round 1 of the arena ran. The held-out test never finished, so pass lines P1 to P5 count as FAIL (not measured). Rounds 2 and 3 were not run. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\arena2\REPORT.md

Why it stopped: the PC sat at 100% CPU from other jobs for hours. My Idle-priority node job got about 1 second of CPU in 1.5 hours. I did not raise priority, because your rule says Idle. All my processes are killed.

Per-round table:

| Item | Round 1 | Round 2 | Round 3 |
|---|---|---|---|
| Arena set B (257 random members, small memory S0 = 400 real members): members rebuilt | 77 (30%) | not run | not run |
| Reach: rebuilt with <=1 piece / <=2 / <=3 | 72 / 76 / 77 | not run | not run |
| New macros stored | 5 | not run | not run |
| Held-out 240: frozen / with macros / random controls | not measured | not measured | not measured |

What I measured:
- **The picker helps a little.** At full memory (2,447 pieces), the best single piece rebuilds 62 of 240 held-out targets. With 2 extra questions on the twins it rebuilds 68 (25.8% to 28.3%). I also checked this for the arena members.
- **Real compositions are rare.** Of the 77 arena members rebuilt in round 1, 42 are only text around x (colour codes, quotes). 30 are one twin piece. Only 5 are real compositions of 2 or 3 pieces. That is about 2% of members.
- **Macro quality is mixed.** About 2 of the 5 macros look real: kebabCase = case:kebab(lodash:words(x)) and isHexadecimal = validator.isHexadecimal(head(x)). The rest are odd or lucky. The hand check of 20 macros could not be done, because only 5 or 6 exist (set A gave 6 more). This fails the "14 of 20 real" line.
- **The old arena set was hard.** The first arena set (set A, 229 members) gave only 6 macros. Its members are much harder: the full-memory single-twin rate is 8.6%, against 30% for the held-out targets. I replaced it with a random set.
- **Reach did not double.** I only have round 1, so P4 is not shown.

Conclusion (partly my argument, not proven):
- Five macros added to a memory of 400 is about 1%. A +5 point gain (12 of 240) is very unlikely.
- A member that is easy to rebuild from the others is a redundant member, so its macro adds little. I did not test this; the "all real arena members" ceiling run was not done.

What I did not do:
- Held-out frozen / macro / random-control evaluation, so the round-1 kill line was not measured.
- Rounds 2 and 3.
- The prior learned from frontier tasks (partc.py is written but was never run).
- The hand check of 20 gained targets.

Design choice (an argument, not tested): I used a small memory S0 (400 members) as the starting memory. With the full memory, a macro of member m is just a copy of m, which is already a piece, so it adds nothing.

Resume when the PC is free: `ARENASET=B python -B rounds.py 1 3 400`, from `fork_az/guided/arena2`. It picks up the saved round 1 in `out/state_s1B.json`. Then run `analyze.py 1` and `partc.py 1`. This takes about 3 hours at normal CPU.

Files are in C:\Users\ilver\Desktop\AI\fork_az\guided\arena2:
- REPORT.md
- PASS_LINES.md
- asearch.js
- rounds.py
- drv2.py
- analyze.py
- partc.py
- find1.py
- mk.py
- mk2.py
- out/state_s1B.json
- out/state_s1.json (set A)
