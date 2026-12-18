# G2 pass lines (written 2026-12-07 BEFORE any G2 number; seen so far: BRIEF, night2/b, night3/b, night4, night2/a reports)

Question: does more real memory keep helping? Grow it cheaply, measure the rebuilt curve past 2,447 pieces.

## Step 1: grow memory
- Source: npm packages from the old search list (night2/a/names.json, ranked by npm popularity score per keyword), NOT in any old pool.
  Order: best rank first. Install scripts OFF. Chunks of ~80 packages, deleted after extraction. Budget <= 12 GB downloaded, C: free >= 30 GB.
- Unit = a function with ONE text input, >=2 different answers on the probe inputs, extracted by night4/closure.js into one standalone file
  with NO external package, NO io module, NO host global; VERIFIED = the unit gives the SAME answer as the original export on ALL 1,863 probe inputs.
- U1 (size): >= 20,000 verified units, different behaviour from each other. If fewer: FAIL, I say the real number.
- U2 (hand check): 20 random units read by hand, >= 18 are really the function they claim (not a stub, not a wrapper of a missing thing). 
- Report: units per package, per hour, per GB, yield by package rank.

## Step 2: rebuilt curve (same 240 held-out targets, k=20, same 1,232 unseen inputs, same REBUILT rule: >=99% all, >=95% informative)
- Strict removal from the start (as night3/b): same library/family, dependency links both ways, same repo, same author, same repo owner,
  shared dependency, near-copy source (4-token overlap > 0.5). New pieces get the same removal. No cut after results.
- Sizes 600, 1,200, 2,400, 5,000, 10,000, 20,000+ (random subsets of allowed memory, 20 draws per size; fewer draws only if I say so).
- Control C1: old memory only, reproduce night3/b FIND 11.9 / 17.5 / 23.1 / 25.8 within 1.5 points. If not: stop and say so.
- Control C2: example outputs shuffled across the 20 examples -> must stay ~0%.
- Control C3: old-only vs new-only memory at the SAME size (is the new memory as useful per piece as the old?). Just reported.
- FIND = best single piece on the 20 examples (shortest source on ties). BUILD = night2/b search.js unchanged; BUILD is quadratic in memory,
  so at big sizes it runs only on a fixed random subset of targets (same subset at every size, incl. the 2,400 control); I say which.
- G1 (main): FIND rebuilt at the largest size >= FIND at 2,400 (25.8%) + 8 points, and the 95% range over libraries above +0. 
- G2: BUILD at the largest size on the subset >= BUILD at 2,400 on the same subset + 8 points (if run).
- G3 (no leak): hand check of 20 successes at the largest size (random 20 of those not rebuilt at 2,400): >= 17 genuine
  (a really independent piece, not same author/library/near-copy under another name). If < 17, the growth does not count.
- G4 (plateau): if the last doubling gives < +2 points, I say "plateau" and where. I give a log-linear and a plateau fit and say what is NOT known.
- Also reported: cost per extra piece (minutes, MB, BUILD seconds), targets still unreachable and what they need (type, state, async, this, closure).

Nothing here is moved after the numbers. Failure stays failure.
