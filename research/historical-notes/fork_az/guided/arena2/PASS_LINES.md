# ARENA2 pass lines (written BEFORE any number; seen: pb REPORT, k1, k67, night2/b + night3/b reports and scripts)

IDEA (proposal): self-reconstruction on real members. A real member f is the TARGET (20 examples of its own behaviour), f and its
relatives (strict removal as night3/b) are removed, the machine tries to rebuild f from the rest. Success = exact judge (>=99% of all and >=95% of
informative unseen inputs, the night2/b rule). Success -> a MACRO (the found program as one new piece, cost 1, with provenance).

WHY THE SETUP IS "SMALL MEMORY S0" (my design choice, stated before running): in the full 2,447 memory a macro of member m is a copy of m, which
is already a piece: it adds nothing. A macro can only add something if m is NOT in the memory the macro helps. So: memory S0 = 600 random real
members (fixed seed). ARENA members = 360 real members NOT in S0 (and not among the 240 held-out). HELD-OUT = the same 240 strict targets (k=20).
Rounds: round r searches (arena members, and then held-out) with S0 + macros of rounds < r. Picker: shortest-cost wins, plus class-A twin
disambiguation: up to 2 extra questions where the equal-cost fitting programs disagree most (asked of the target; same for every condition).

CONDITIONS on the 240 held-out (all with the same picker, same S0, same strict removals, same unseen inputs):
 F0  frozen S0
 Mr  S0 + macros of rounds <= r (each macro used only for targets whose removed set does not touch its provenance; provenance = pieces inside + the member it rebuilds)
 RCr control: S0 + SAME NUMBER of RANDOM compositions (same kind mix: pipe / fallback / wrap), non-degenerate, built from S0 pieces, no solving
 RMr control: S0 + SAME NUMBER of RANDOM real arena members (the real thing; reference for "more memory")
 (a macro that is behaviour-identical to a piece already in S0 is dropped: it adds nothing.)
Reach (per round, on the 360 arena members): number rebuilt with expanded depth <= 1, <= 2, <= 3 (depth = number of base pieces in the program).

PASS LINES (all must hold; "partly" = FAIL):
 P1  round-3 held-out rebuilt M3 >= F0 + 5 points (>= 12 of 240) AND paired bootstrap-over-libraries 95% interval of M3 - F0 excludes 0.
 P2  M3 > RC3 (random compositions) paired, interval excludes 0.
 P3  M3 > RM3 (random real members, same count), difference > 0 (reported with interval). [this is the strong bar: the arena must pick better than chance]
 P4  reach at depth <= 3 more than doubles from round 1 to round 3.
 P5  hand check: >= 14 of 20 macros are real compositions (not copy / trivial wrapper), and >= 70% of the gained held-out targets are real (not hidden copy / relative / trivial).
 KILL: round-1 gain M1 - F0 <= +1 point (<= 2 targets) -> round 1 is declared FAIL (rounds 2,3 are cheap here, so I run them as DIAGNOSTIC and say so; they cannot rescue a kill).
 L (learned prior, part C): with the SAME small search budget (K candidate pieces per level), prior learned from FRONTIER successes only
   (solved by the big search, not by the small one) must beat the RANDOM prior and the SHUFFLED prior by >= 5 targets of 240 paired. Else FAIL.
Never rounded: a failed line is reported as FAIL.
