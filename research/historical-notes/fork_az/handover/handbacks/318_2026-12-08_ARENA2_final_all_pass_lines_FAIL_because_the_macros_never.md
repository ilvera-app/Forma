time: 2026-12-08T01:54:34.251Z
source: agent-a5f31708ed26f8003.jsonl
(helper output, saved verbatim; not owner text)

ARENA2 final: all pass lines FAIL, because the macros never changed a single held-out target. Report: C:\Users\ilver\Desktop\AI\fork_az\guided\arena2\REPORT.md (progress.md has one line per step).

Setup: start memory S0 = 400 real members, 257 arena members outside S0 and the 240 held-out, 240 strict held-out targets, picker with 2 twin questions. Priority: BelowNormal and Idle were starved by other jobs, so the runs finished at Normal priority.

Per-round table:

| Round | Arena rebuilt (of 257) | Reach by program size (<=1 / <=2 / <=3 pieces) | New macros | Held-out rebuilt: frozen / macros / random-shape macros / random real members |
|---|---|---|---|---|
| 1 | 77 | 72 / 76 / 77 | 5 | 56 / 56 / 56 / 56 |
| 2 | 78 | 73 / 77 / 78 | 0 (5 repeats) | same pieces as round 1, same result (not rerun) |
| 3 | 78 | 73 / 77 / 78 | 0 | same (not rerun) |

- **Held-out:** without the picker every column is 53. No held-out target changed in any condition (0 of 240 differ from frozen).
- **What the arena found:** of the 77 round-1 successes, 42 are only text around x, 30 are one twin piece, and 5 are real compositions.
- **Pass lines:**
  - P1 (M3 >= frozen + 12): FAIL, gain is 0.
  - P2 (beat random-shape macros): FAIL, equal.
  - P3 (beat random real members): FAIL, equal.
  - P4 (reach <=3 doubles): FAIL, 77 -> 78 -> 78.
  - P5 (hand check): FAIL. Only about 1 of 5 macros is a real rebuild (case:kebab(lodash:words(x)) for kebabCase). The other 4 are odd programs that look like luck. There are no gained targets to check.
  - Kill line (round 1 gain <= +1): hit, gain 0.
- **Mid memory:**
  - S0 = 1,000, first 80 held-out targets only. The arena rebuilt 94 of 257 and made 4 macros. Held-out frozen / macros / random-shape / random real members is 22 / 22 / 22 / 22. No gain.
  - Memory 2,447 was not run; the arena is about 40 times slower there.
  - Untested argument only: at full memory a macro of member m is a copy of m, which is already a piece. So macros can only help on a small memory, and even there they did not.
- **Prior learned from frontier tasks (S0 = 400), line L: FAIL.**
  - Small budget is 6,000 pairs per target against 30,869 for the big search. It solves the same 77 arena members as the big search, so the frontier (big yes, small no) is 1 task and there is nothing to learn from.
  - Held-out with the same small budget: big search 56. Random prior 54 and 51. Prior from frontier 54. Prior from all successes 53. Shuffled prior 55 and 53. The learned prior ties random.
- **Only real gain:** the twin picker. At full memory (2,447 pieces) the best single piece rebuilds 62 of 240 targets without the picker and 68 with it. At S0 = 400 the count goes 53 to 56.

Reading: self-reconstruction from a small memory mostly finds twins and text wrappers. Real compositions are about 2% of members and repeat from round to round, so macros do not compound and add nothing the search could not already find. This is "more memory"-level at best, and not even that. The expensive search was not needed either.

Not run: held-out evaluation for rounds 2 and 3 (identical pieces, so identical by construction), the full-memory (2,447) arena, and the 20-gained-target hand check (no gains exist).

Fixes along the way: the earlier apparent hangs were my own mistakes, not starvation. The restart skipped the held-out step, and two duplicate writers corrupted a results file. I repaired the file and re-ran.

Files in C:\Users\ilver\Desktop\AI\fork_az\guided\arena2:
- REPORT.md
- PASS_LINES.md
- progress.md
- asearch.js
- asearch_c.js
- rounds.py
- held_a.py
- partc.py
- find1.py
- mk.py
- mk2.py
- out/state_s1B.json
- out/held_s1B_a.jsonl
- out/heldC_s1B.jsonl
- out/held_s1B1000_a.jsonl
