time: 2026-12-07T22:04:58.275Z
source: agent-a0f7c761d6d8b387b.jsonl
(helper output, saved verbatim; not owner text)

K1 REPORT (full text is in C:\Users\ilver\Desktop\AI\fork_az\guided\k1\REPORT.md; also SOURCES.md, DESIGN.md, PASS_LINES.md, farm\ratchet.log).

VERDICT: The knowledge farm works and is safe, but the first run on the new source (PyPI) failed its size line and added +0 rebuilt targets. The ratchet also found a bigger problem. More raw memory with the 20-example "shortest wins" rule gives 57 of 240 instead of 62, because of false friends. The next step is the picker, not more downloads.

SOURCE CHOSEN: PyPI pure-python wheels (py3-none-any), taken from the hugovk top-15k list. It needs no new toolchain and is a new language world. It uses the same 1,863 probe inputs and the same answer serializer and hash as the JS pool, so python and npm pieces can be compared.

RESEARCH (what I read; the rest of SOURCES.md is my own knowledge, marked ESTIMATE):
- hugovk top-pypi-packages: 15,000 projects, monthly, free.
- tc39/test262 page: over 50,000 test files, Node runners. I could not see the licence from that page.
- Rosetta Code copyright page: GFDL, not compatible with most software licences.
- crates.io data-access search: 1 request/s, descriptive user agent, daily DB dump.
- Exercism python track search: MIT licence, example solutions plus tests.
- Ranking by my judgement:
  1. PyPI.
  2. Exercism, Rosetta and MDN are tiny but exact, so they fit as gold test sets rather than as growth.
  3. test262 and CPython tests work as verifiers, not as new functions.
  4. crates.io and Go need a compiler here.
  5. Competitive-programming sets have few distinct behaviours and use stdin programs.
  6. Stack Overflow dumps have no tests.
  7. Lean/Mathlib is a different kind of knowledge.

WHAT I BUILT (all in k1/, nothing else touched):
- farm/farm.py: resumable (chunks.done), rate limited (4 threads), unzip only, no install scripts, 6 GB and disk-below-20 GB stops, STOP file, scratch deleted each round.
- farm/worker.py: static ast closure extractor and sandbox. The sandbox is python -I -S -B, cleared env, an audit hook (no writes, no reads outside the package, no sockets/ctypes/subprocess), and a Windows job object (1 process, 1.5 GB). A unit counts as VERIFIED only if it matches the original function on all 1,863 inputs and is deterministic. Quality gate: at least 20 non-error answers and at least 3 distinct.
- farm/ratchet.py: re-measures the 240 held-out targets with strict removal, runs the controls, and writes one line per run to ratchet.log. It alerts on drops and lists the lost targets.
- Licence, version, author, repo and deps are stored per unit.

RESULTS against the pass lines that were written first:
- Y1 (at least 2,000 verified new units): FAIL. I got 243 verified units, 196 of them different in behaviour from the old pool plus npm (47 = 19% exact overlap). That came from 600 names, 430 wheels and 69 MB (1% of the 6 GB budget). It took 39 min of compute at Idle priority, about 375 units/hour. The first 300 names gave 170 units and the next 300 gave 73. A text-keyword name order did not help (more duplicates). I stopped on purpose because the yield per package was falling.
- Y2 (at least 30% new behaviour classes): PASS. 51% of python units have best agreement under 90% with any npm/old piece, and 40% under 70%. The same measure for npm against old is 63% and 51%, so python is not more novel than npm. That is about 510 new classes per 1,000 units.
- Y3 hand check: PASS, with caveats. I read 26 units and all are the real function they claim (0 stubs). About 5 of 26 are trivial, and some are really list functions run here on text.
- R1 (no drop with python added): PASS, 62 before and 62 after.
- R2 (growth of at least +3 targets): FAIL, +0. 196 random npm pieces also add +0 (61.6 +- 1.3), so python is as useful per piece as npm, which is not at all at this size.
- R3 (leak hand check): nothing to check, 0 new rebuilds.
- Controls: C1 old-only = 62/240 = 25.8%, which matches night3/b. C2 shuffled examples = 2.
- Cost: 2.4 min and 0.28 MB per stored unit. 0 units rebuilt a new target. About 5 min per new class under 90% agreement.

ALERT FROM THE RATCHET: with all memory (old 2,447 + 9,707 npm from G2 + 196 python), the held-out count is 57 instead of 62. 12 targets were lost and 7 gained. I looked at all 12.
- A different new function matches all 20 examples, is shorter, and wins the tie. It then fails some unseen inputs (agreement 0.80 to 0.99).
- Example: trim-whitespace:trailing beats trim-right.
- This may also affect G2's own full-memory line. I read G2's data but changed none of its files.

STEADY-STATE DESIGN (PROPOSAL, in DESIGN.md):
- The loop is: pick, fetch, extract, sandbox run, fingerprint, verify, dedupe by behaviour, store with provenance, delete downloads, then the ratchet.
- Ratchet alerts: old-only control not 62 +-4, shuffled control above 5, a drop against the last run, or a new rebuild that fails the hand check.
- Daily on this PC: a Windows scheduled task every 4 h running `python fork_az/guided/k1/farm/farm.py 6 60` and then `python fork_az/guided/k1/farm/ratchet.py`, about 25 min at Idle priority. I did NOT create the task; it needs the owner's yes.
- Start by hand with the same commands. Stop by creating the empty file fork_az/guided/k1/STOP, which ends the run after the current round. Rerun to resume.

HOW FAR KNOWLEDGE CAN GROW ON THIS PC (ESTIMATE, not measured):
- PyPI top-15k would give roughly 3,000 to 4,500 more units, about 20 to 40 hours of Idle compute, with downloads of about 10 GB over the whole run, deleted each round. Stored data is tiny (about 20 MB per 1,000 units).
- Raw pieces could reach about 15,000 to 20,000 with npm plus python.
- The limit is picking (telling near-twins apart), not download or disk.

SAFETY: no install scripts, sandboxed execution, generic user agent with no personal data, Idle priority, farm plus one worker (2 processes), scratch empty, C: has about 95 GB free. I did not touch e2e, pv4, night*, G2 files, the Lean kernel or Ilvera OS. All my processes have ended.

3 BEST NEXT IDEAS (proposals, untested):
1. Fix the picker first. Among pieces that fit the 20 examples, ask the 1-3 inputs where the top pieces disagree most, then pick. The goal is to lift the 12k-piece count from 57 to 70 or more, and the pass line is above 62.
2. Widen what counts as a python unit to numbers, lists and 2-argument functions. 574 of 988 functions were dead only because the input was not text, so yield could rise 3 to 5 times for the same download.
3. Add Exercism, MDN and CPython test expectations as a second held-out gold set, so the ratchet cannot be fooled by the npm pool.

WHAT WOULD MAKE ME DROP THIS LINE: if the better picker (idea 1) does not lift the 12k-piece count above the 2,447-piece count, more memory is not the lever. The farm should then stop at npm size.

FILES (all under C:\Users\ilver\Desktop\AI\fork_az\guided\k1\):
- REPORT.md, SOURCES.md, DESIGN.md, PASS_LINES.md
- farm\farm.py, farm\worker.py, farm\ratchet.py, farm\handcheck.py
- data\pypi\*.jsonl, *.npy and *_meta.json (3.9 MB)
- chunks.jsonl, farm.log, ratchet.log, ratchet_20261207_230355.json (the newest ratchet run, with the lost-target list)
