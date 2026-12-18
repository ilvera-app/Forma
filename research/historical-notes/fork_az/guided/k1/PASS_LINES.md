# K1 pass lines (written 2026-12-07 BEFORE any K1 number)
Source chosen: PyPI pure-python wheels (py3-none-any), top-downloaded list (hugovk top-pypi-packages). New LANGUAGE world.
Unit = top-level python function, ONE positional text input, closure of same-module helpers/constants + stdlib imports only
(no io/os/subprocess/socket/network modules), >=2 different answers on the same 1,863 probe inputs, answers hashed with the SAME
serializer as the JS pool (so they are comparable). VERIFIED = extracted unit gives same answers as the original function inside its module on ALL 1,863 inputs
(if the original module cannot be imported, the unit is NOT verified and NOT counted).
Budget: <= 6 GB download total; C: free > 20 GB; <= 2 processes; Idle priority; scratch deleted; keep units + fingerprints only.
- Y1: >= 2,000 verified, behaviour-distinct new units.
- Y2: >= 30% of them are NEW behaviour classes: best agreement with any pool piece (old 2,447 + g2 npm) < 90% of probe inputs.
  Control: same measure for a random sample of g2 npm units vs old pool (npm-vs-npm novelty) -> reported beside it.
- Y3 hand check: 20 random units read by hand, >= 18 are really the function they claim (not stub / not a wrapper of missing thing).
- R1 (no drop): FIND rebuilt on 240 held-out targets (strict removal, same rule as night3/b; python pieces of the same family/name stem, same author or near-copy removed) with old+python memory >= old-only memory (no drop; same random subsets for both).
- R2 (growth trend): rebuilt vs memory size curve reported with python pieces added; counts +N targets over old-only. Pass = at least +3 targets (1.25 points) at full old+python vs old only AND python pieces at least as useful per piece as random npm pieces of the same count, or I say they are less.
- R3 leak: hand check of every newly rebuilt target (up to 20): genuine = independent function with the same behaviour, not a port of the target's library. Count only genuine.
- C1 control: reproduce old-only FIND at full ~ 25.8% (+-1.5). C2: shuffled examples -> ~0%.
- Report: yield per hour, per GB, new classes per 1,000 units, overlap with npm pool, cost per added useful unit (minutes/MB per unit that rebuilt a target or is a new class).
Failure stays failure.
