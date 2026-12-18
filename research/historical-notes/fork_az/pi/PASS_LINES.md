# PI pass lines (written BEFORE any result)
Setup: finder = policy that spends Q queries over input strategies ("arms" = E6 generator tags: plit, fn, obj, objp, objr, objall, objmiss, sm, arr, num, base, lit, rnd, prod).
Finder learns ONLY from planted bugs (planter mutants of TRAIN-repo functions). Real fixes of TRAIN repos are used only for the planter's kind prior.
Held-out = real bug pairs of TEST repos (repo split by md5(pkg) mod 2), never seen by finder or planter.
Success = within Q queries one input exposes a CONFIRMED behaviour difference (fix vs parent; both sides repeat their own answer on fresh copies).
Baselines at same Q: E6 breaker (native order of the E6 stream, no learning), random-boundary (uniform draws from the 'base' edge dictionary), round-0 finder (uniform over arms), shuffled-policy control (learned plan with arm labels permuted).
P1 (main): after N=4 self-play rounds, finder success@8 >= 1.20 x E6 breaker success@8 on held-out real pairs; paired difference per pair, 95% bootstrap CI over repos must have lower bound > 0 (relative gain point estimate >= 20%).
P2: shuffled control within +-5% (relative) of round-0 finder / not above E6 baseline by the same margin (flat).
P3: same as P1 at Q=32 (reported, not required).
K (early kill): if the round-2 finder's held-out real success@8 is not above the round-0 finder's, stop and report FAIL.
H: hand check of 20 random held-out successes: all real behaviour differences (not noise, not only a crash on a type error where fix and parent both mishandle). Report count of pure type-error-only successes separately.
Planter side (reported, no line): share of planted bugs that are valid (differ somewhere), share equal to a real fix type (kind and exact token edit signature, reversed real fixes of train repos).
Nothing is moved after the numbers.
