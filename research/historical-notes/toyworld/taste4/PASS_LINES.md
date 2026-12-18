# Pass lines for taste4 (written 2026-11-23 BEFORE the final runs; not to be changed after)

Question: aim the refinement rounds at things the owner cares about: (a) RUN COST (fast code), (b) EDIT ROBUSTNESS (edits break little).
Dev data only is used to tune (dev = the 200 splitter_v2 test wishes with index % 6 == 0; dev repos = repos 100..109 of rebuild final).
Final = the other 1000 test wishes (a); the first 30 repos of rebuild/data/wish_final.json (seed 777), 50 random edits each (b).

## (a) RUN COST
Run cost of a program on one input = number of nodes it actually runs (x, y, constant, add, if each count 1; an `if` runs its
condition and ONLY the branch it takes). Per wish: mean over the 256 inputs, and worst over the 256 inputs.
Round 0 = raw-A, k=1 then widen (same as taste2). Round r = subtrees at depth r-1 get a new proposal; a proposal is kept ONLY if it
rebuilds exactly AND its run cost on the cells that subtree serves is strictly lower AND no cell gets worse than the worst
case of the whole program at the start of the round. Otherwise the old subtree stays.
Each proposer is judged on its own:
 A0. WRONG = 0 after every round: both core.ts evaluators (verify.ts) AND numpy. The run cost recomputed by verify.ts (independent code) equals
     the python number for every program (0 differences).
 A1. SOLVE: 1000/1000 after every round (equal to round 0).
 A2. MEAN RUN COST at round 3 <= 0.85 x round 0 (ratio of the means over the wishes).
 A3. WORST CASE: mean worst-case cost at round 3 <= round 0 (not worse).
 A4. CHECKS: total checks up to round 3, mean per wish <= 4 x the round-0 mean.
 A5. MONOTONE: per wish, mean run cost never goes up from round to round.
Reported, no line: distance to the best possible (exhaustive search on a sample, method written in the report); size change.

## (b) EDIT ROBUSTNESS (30 repos, 50 random edits each = 1500 edits per variant)
Edit = one public wish changes to another solvable behaviour (a random small change of the rebuilt program: a subtree replaced by a leaf,
a constant changed, then/else swapped, or a constant added). Every variant gets the SAME 1500 new wishes. Each edit is applied alone to the base repo.
Variants: (i) PLAIN rebuild (builder.py as in rebuild); (ii-a) REUSE: after the plain rebuild, rounds re-plan each public function with every
piece of the repo allowed for reuse, kept only if exact and the function has fewer private pieces (pieces only it uses);
(ii-b) INDEP: same rounds but only pieces that are basic or already shared by >=2 publics may be reused (no new link to another function's private piece).
Measured per edit: lines changed = lines added + lines removed + 1 for the edited public line; other public functions touched = other
public functions whose own line or any line they use changed; coupling = mean over publics of the number of OTHER publics sharing a piece with it.
 B0. CORRECT: after every edit the edited public and ALL other publics are exact (builder check AND verify.ts on the written text); wrong = 0;
     "can't" for a variant <= its count for PLAIN (+0).
 B1. OTHER PUBLICS TOUCHED = 0 for every edit, all variants.
 B2. LINES CHANGED per edit: mean of (ii-a) and (ii-b) each <= PLAIN (not worse); ideal: at least 10% lower for one of them.
 B3. COUPLING of (ii-b) <= 1.25 x PLAIN (independence kept). (ii-a) coupling is reported only.
 B4. The variant repos themselves are exact for every public function before any edit (0 wrong).
 B5. Time: whole job under 50 minutes wall, at most 4 processes.
