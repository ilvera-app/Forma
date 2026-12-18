# HANDOFF (written 2026-12-10 07:35, before the main session compacts). READ FIRST.
# >>> 2026-12-11: experiments PARKED. Read fork_az/ARCH_PREP.md for the weekend architecture talk. <<<

## A. Where everything is
- fork_az/OVERVIEW.md: one-page overview for the owner (architecture, works/failed, why growth was slow, plan).
- fork_az/MASTER.md: the one file (goal, numbers, live log at the bottom). Append a line after every result.
- fork_az/handover/handbacks/: 358 helper final reports saved VERBATIM (includes the full BIO1 table of 40+15 mechanisms, TRIAD2, EXP1/2, LOOP2 etc.). Highest numbers = newest.
- fork_az/handover/OWNER_MESSAGES.md: every owner message verbatim, in time order (239).
- fork_az/guided/<track>/REPORT.md and PASS_LINES.md: per-track reports and code.
- Older overviews: STATE.md, fork_az/SUMMARY.md, fork_az/PLAN.md, worldmodel/VISION.md (owner's core vision, wins over other files), worldmodel/MODEL.md.
- Full chat transcript: C:\Users\ilver\.claude\projects\C--Users-ilver-Desktop-AI\510ea0fa-5d00-4a9d-a945-08c06b7f0eb8.jsonl

## B. RUNNING NOW (resumed 07:30 after a session restart stopped them at ~02:30)
| track | agent id (SendMessage to resume) | folder | time box | what |
|---|---|---|---|---|
| LOOP3 (DONE ~09:10, see REPORT) | a809260649555b23e | fork_az/guided/loop3/ | ~4 h from 07:30 | real code push (typed pipeline DSL with regex/string/list ops; helper library, options, state) + bigger algorithms + aid reduction; report wall time per unit |
| AUTO1 (DONE ~10:00) | ac123bc6a3b08ca19 | fork_az/guided/auto1/ | ~3 h from 07:30 | autonomous teacher/solver/judge loop, arms x seeds; control for by-construction library reuse (nocomp.py) |
| BLUR1 (DONE ~09:45) | a3a7795003b533038 | fork_az/guided/blur1/ | ~4 h from 07:30 | blurry-to-sharp synthesis for speed: sound abstraction pruning, compose from proven parts (split given vs found), sharpen-in-rounds repair, 20-50 function project with a contract change |
| LIFT1 (DONE ~10:15) | acb51264ed25571a8 | fork_az/guided/lift1/ | ~6 h from 07:45 | lift real JS source into exact IR, improve/normalise, derive twins, rewrite rules that compound |
| FAST1 (DONE) | afb18f44b7a715eeb | fork_az/guided/fast1/ | ~6 h from 07:45 | 30-300x faster engine (SIMD, incremental, sound pruning, multicore), reach per time budget |
| CLEAN3 (DONE) | a126d12858589122c | fork_az/guided/clean3/ | ~5 h from 07:50 | accuracy toward 99.99%: quarantine, adversarial checks, two witnesses |
| PLAY1 (DONE) | a2982fa475de494f6 | fork_az/guided/play1/ | ~5 h from ~09:15 | free play, learn what blocks do, guided search, compounding rounds |
| SPLIT1 (DONE) | a217baeaa57bc4f56 | fork_az/guided/split1/ | ~4 h from ~09:50 | find splits by factor test vs library; growth |
| CLEAN4 (DONE) | a95a99574eeb4e061 | fork_az/guided/clean4/ | ~4 h from 10:25 | honest 0.1% bound, hidden state, oracle for silent 14% |
| LIFT2 (DONE) | ae4645bb5da9f5ce8 | fork_az/guided/lift2/ | ~4.5 h from 10:30 | regex reasoning, coverage 80%, rebuild real functions from traces |
| COMBO1 (DONE) | a3145686d8edc7f9b | fork_az/guided/combo1/ | ~3 h from 12:20 | fast leftover + kernel/label + 2-step joins + goal-directed play on 86 held-out |
| CLEAN5 | ab6e432f0f9163220 | fork_az/guided/clean5/ | ~6 h from 12:35 | census of all trusted pieces vs originals, fixed slow rule, stronger inputs | DONE 15:22 |
| CLEAN6 | ac04de45617882a80 | fork_az/guided/clean6/ | ~4.5 h from 15:23 | close the 0.01% gap: extractor fix, more fault kinds, ~300 held-out faults, re-census | DONE 18:37 |
| PROJ1 (DONE) | a10450091f3014583 | fork_az/guided/proj1/ | ~2.5 h from 13:35 | whole real packages: read, check, edit, verify, time |
| PROJ2 | accb2270eea92c788 | fork_az/guided/proj2/ | ~2.5 h from 13:55 | pipeline on all packages, arg shapes, wish catalogue, bug precision | DONE 15:30 |
| PROJ3 | a1acbe050aa86b65a | fork_az/guided/proj3/ | ~4 h from 15:31 | precision, no-regression guard, wishes by search, fix once apply everywhere | DONE 16:37 |
| PROJ4 | a563f3c6fee53288f | fork_az/guided/proj4/ | ~3.5 h from 16:37 | held-out test of frozen PROJ3 on new packages; chaining; group by cause | DONE 18:00 |
| RESEARCH | aad480c3de0382d9d | fork_az/guided/loop_research/ | ~45 min from 17:34 | how to make self-improvement compound | DONE 17:37 |
| SELF1 | af2f513d013c8eb12 | fork_az/guided/self1/ | ~6 h from 17:34 | build the self-improving loop, held-out curve, ablations | DONE 20:53 |
| SELF2 | a72898ce91b13ff95 | fork_az/guided/self2/ | ~6 h from 20:54 | guide on big real pool; does it keep rising with more real data | STOPPED 21:25 (owner refocus) |
| SORT1 | a2e34815f88fec172 | fork_az/guided/sort1/ | ~3 h from 21:26 | sorting: self-optimizing with learned intuition | STOPPED 21:34 (misread) |
| SORT2 | af5fb071a040e5e80 | fork_az/guided/sort2/ | ~3 h from 21:34 | general architecture on sort testbed, buggy slow -> fast, no sort knowledge | DONE 23:09 |
| SORT3 | aa9d03281be1f337f | fork_az/guided/sort3/ | max 2 h from 23:09 | fill gaps: changed-spec children, language, multi-round intuition, transfer | DONE 23:42 |
| SORT4 | a6cb387ef8d8bbf6f | fork_az/guided/sort4/ | ~2 h from 23:43 | invent moves from primitives; compounding ladder | DONE 00:12 (stopped early, parked) |
| JEPA1 DONE | ab1449dd0d84ec4c3 | fork_az/guided/jepa1c/ | max 90 min from 09:45 | good/bad views on programs; fix transfer gap |
Each sends ONE final report; some cannot write REPORT.md ("Write refused"): then save the hand-back into the folder myself and append a MASTER line. If a session restart stops them: SendMessage "resume from progress.md".

Early numbers (NOT final):
- LOOP3 checkpoint 1: fast exponentiation FOUND from spec widths 2-4 (exact on 5,596 checks to width 64); integer sqrt found (step count W/2 GIVEN); binary search running; real-code DSL run in progress (a 7.4 GB memory blow-up was fixed).
- AUTO1 first run (seed 1): 105 families solved over 12 rounds, 0 wrong in independent audit, 11 teacher lessons, library reuse 91% in rounds 7-12 (BY CONSTRUCTION: composite families); 16 runs finished before restart; cost matches/beats textbook on 17 of 23 families in one table.

## C. Owner's latest directions (keep the meaning)
1. 2026-12-10: "bite down": when something fails find out WHY and try variations; get the loop method to REAL CODE and REALLY BIGGER problems with really smart solutions.
2. 2026-12-10 07:28: make the algorithm go FAST, maybe blurry-to-sharp; exponential, but most importantly reach immense logic and be ultra fast: a code project takes far less time than with LLMs, more consistent across the project, more logical, fewer bugs.
3. Next step he named: self-teaching without humans, teacher as support, judge; "ik ben blij dat we iets hebben, maar is dit ook waardevol".
4. Focus the SOLVER: take a problem, solve it in many ways, keep improving, invent, understand deeply. Log-linear growth is not good enough.
5. Brain-like ideas wanted (feelings, nervous system, dreaming, changing memory, data is not truth, brain regions); store the world so it is predictable.
6. Standing /goal (a Stop hook keeps pushing, "not satisfied"): near-exponential growth, keeps training itself, ~99.99% correct, little outside aid.
Question I asked him that is still open: may AUTO1's curriculum include a real-code family (default used: exact families first, real code as separate LOOP3 track).
Older pending decisions: 30 taste pairs (fork_az/guided/x3/OWNER_30.md), daily knowledge-farm schedule yes/no, ratchet tolerance rule, merge discussion (only with the owner), GPU readiness test offer (no rental without clear yes).

## D. How to talk to him / hard rules
Short plain words, no jargon, at most ONE question; he writes English and Dutch (answer in his language). Honest: never round a failure into a pass; label untested ideas as proposals; look at examples before trusting numbers. No money/GPU rental, no other machines, never touch "Ilvera OS"/laptop "ilvera" (read-only only, no secrets). Lean kernel sha a109d06941d54fd4 unchanged. Disk C above 20 GB (now ~104 GB free). CPU <= ~85%, BelowNormal, never restart pr5/tools/guard.ps1; on lag complaints go lighter, never stop everything. Third-party code only under node --permission (no writes/child processes, cleared env, network blocked). Public libraries/datasets ok to download; ask before big model weights. Keep email/name private. May close stale processes. Standing permission to build non-dangerous things.

## E. Results since 2026-12-08 (details: <track>/REPORT.md)
WORKS
- Exact judge anchor needed (judge error 0.09 vs 0.74 without) [TRIAD1]; headroom judge +-1 for 87-95% [TRIAD2]; solver experiment moves gap 1.3 vs 10.6 [TRIAD2].
- Meet-in-the-middle: held-out 90 -> ~130 of 240 [EXP1/EXP2]; C engine 17-63x faster [ZERO5].
- Knows when it has no answer (AUC 0.93-0.95), 36% fewer questions per success [BR2].
- Restricted interpreter predicts 92.2% of no-twin real functions vs lookup 10.3% (it is execution, not learned) [DERIVE1]; searched its own interpreter rules, some oracle-free, but only +0.65 coverage [INVENT1].
- LOOPS: with a given DO combinator 6 of 8 hard bit tricks, width-general [LOOP1]. WITHOUT a given combinator, schema search from widths 2,4,8 finds loops for 11 of 12 families + smear + reverse; absdu needed one order primitive; bitonic sort induced from n=2,4 exact to n=32; gcd found; width doubles per round (by construction of the ladder); aid index 0.78 -> 0.44 [LOOP2].
- Replay removes forgetting [PRED1]; cheap triage: top 10% finds 83% of known bad units [CLEAN2].
DOES NOT (yet)
- Real code with loop schemas: only 48 of 1,802 usable units (2.7%); causes: helper calls 616, regex 434, options 146, split/join 122 [LOOP2].
- No exponential learning curve on real code; PRED1 log-linear +1.4 per doubling; 58% of functions have no behaviour twin.
- Learned teacher, size-stretch source, bandit chooser, mode controller, test-time adaptation, macros/abstraction libraries (hurt), diversity pick, small frozen translator (5% vs real tests 30%), distance bonus on strong guide (+4/+2): all failed.
- Accuracy: stored knowledge ~1% wrong or unsupported (0.5-1.5%), ~100x above 0.01%; 99.99% needs ~30,000 clean audits; cheapest next: quarantine 95 twin-claim + 11 slow pieces, re-sample [CLEAN2].

## F. Next steps (in order)
1. Collect LOOP3, AUTO1, BLUR1 reports; save them; tell the owner plainly; log in MASTER.
2. Follow failures with variations (owner's "bite down"): real-code causes first.
3. One-page STATE (architecture + verdicts) for the owner (promised in the 2026-12-10 plan).
4. Quarantine step from CLEAN2 (light CPU).
