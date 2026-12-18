# Pass lines for taste3 (written 2026-11-23 BEFORE any dev or final run; not to be changed after)

Base = taste2 C2 (taste model raw-C, k=1 then k=2 to re-split subtrees), round 0 = raw-A. Same 1200 test wishes.
Settings are chosen ONLY on a dev set = 200 wishes (test index ti % 6 == 0). Final numbers = the other 1000 wishes only.
Accept rule unchanged: keep only if rebuilt exactly AND strictly fewer parts (or same parts, shallower); never deeper.
Numbers are taken after the last round (max 5 rounds; early-stop variants stop earlier). "checks" = round 0 + all rounds, mean per wish, divided by round-0 mean.
Lines for EVERY variant: wrong = 0 (verify.ts, both core.ts evaluators, and numpy); solve = 100% = round 0 (same wishes).
V1 early stop: size within 0.003 of the same wishes' C2 (no-stop) size; checks <= 3.5x round 0.
V2 root k=3: size <= 1.045; checks <= 4x.
V3 two levels at once: size <= 1.045; checks <= 5x.
V4 targeted: size <= 1.05; checks <= 3.5x.
V5 best combination: size <= 1.04; checks <= 4x; depth over shallowest <= 0.25.
Report also (no line): accepted per round, wishes at exactly best size, round-3 numbers, examples.
