# night1/c pass lines (written before any result of either test; all ideas are PROPOSALS)
Written: 2026-12-06 00:10

## Test A "Clamp and settle": can a real failing test be made to pass by clamping ONE runtime truth value (no code written)?
Data: j1 prepared real bugs (fix passes, parent fails), sandboxed runner j1/judge.py. All splits (nothing is learned).
Files looked at: the source files the real fix changed (file known = same help j1 had; stated limit).
Sites: conditions of `if` and `?:` in the parent file. Modes: clamp true, clamp false, flip. Max 60 runs per bug, sites in seeded random order,
functions that never ran (j1 coverage, where present) dropped. Bugs in seeded random order, time box about 55 min.
Excluded: bug whose test passes with a do-nothing rewrite of a site (flaky), bugs with 0 sites (reported).
 A1: share of tested bugs with >=1 passing clamp >= 25%   (j1 exact-fix reach was 8%).
 A2 (control = wrong location): pass rate per run at sites in functions the real fix changed >= 3 x rate at sites in other functions.
 PASS needs A1 and A2. Also reported (not a pass line): hand look at hits.

## Test B "Shape crystals": do the type clashes that stop typing vanish if each function is split by the shape of its inputs?
Data: the 181 bench functions' recorded real calls (cp1/rec); only functions that are untyped in e2e today.
Shape (fixed now): per argument: typeof / null / array<set of element tags> / object{sorted keys} / class name.
Watched values: every local variable read, property read and call result inside the function; same tag function but arrays = element tag set, objects = 'object'.
A clash = one watched place sees 2+ tags (undefined/null next to one other tag is allowed: that is Option).
Population: untyped functions with >=1 clash over all their calls.
 B1: share of population with no clash inside any shape, using <= 8 shapes >= 60%.
 B2 (control): same group sizes but calls shuffled between groups resolves <= one third of B1's share.
 B3: for the B1-resolved functions, shapes seen in half of the calls (split by case id hash) cover >= 95% of the other half's calls.
 PASS needs B1, B2, B3. This does NOT claim the functions become typed Rust; it only tests the core assumption.

## Added 00:50, before run 2 (pass lines unchanged)
Run 1 of test A is VOID: j1/envs (the installed test tools) disappeared while it ran (last change to folder j1 00:28:56; not done by my scripts as far as
their code allows; who did it is not confirmed). A check showed the REAL fix could not pass either ("mocha is not recognized").
Seen from run 1 before this note: 1 passing clamp in about 120 bugs, not trustworthy.
Run 2: same seeded bug order, same sites and modes. Each bug installs its own tools in night1/c/envs (npm --ignore-scripts, as bd3) and is only
counted if, right then, the real fix passes and the parent fails (positive control). After the clamps the real fix is run once more; if it fails, the bug is dropped.
Time box 45 min.
