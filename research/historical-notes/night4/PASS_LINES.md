# N4 pass lines (written 2026-12-06 BEFORE any extraction number was seen)
Words: "unit" = the extracted self-standing file. "ref" = the original function run inside its real module (whole original file(s) loaded, function captured).
Tier X (extractable) = every outside name resolved (helper, constant, same-package import, class, namespace member); external npm packages and
  node built-ins may stay as require() but are LISTED; no unresolved name, no class method, no cycle, no "uses this".
Tier S (strict self-contained) = Tier X and no external package, no IO module (fs, os, net...), no host global (window, process, document...).
VERIFIED = unit loads, ref loads, and unit and ref give the same result (value or error name) on ALL ~1,260 fixed probe calls, run under node --permission.
(If ref cannot load, e.g. an external package is not installed anywhere here, it is counted as NOT verified, listed by cause.)
Denominators: pool = the 2,238 held-out functions of night2/a (all counted, also those we cannot even locate); pairs = the 2,970 night3/d pairs.
## Lines
- P1 pool: Tier X and VERIFIED >= 80% of 2,238.
- P2 pool: Tier S and VERIFIED >= 50% of 2,238.
- P3 pairs: BOTH sides (parent and fix) Tier X and VERIFIED >= 60% of 2,970.
- P4 pairs: both sides Tier S and VERIFIED >= 35%.
- P5 correctness: among units where ref and unit both load, units that DISAGREE with ref on any probe <= 1%. Every disagreement is read by hand and given a cause.
- P6 hand check: 10 pool + 10 pair extractions read by hand: 0 that I judge wrong (missing or extra code that changes meaning).
Anything under a line is reported as FAIL, not rounded.
