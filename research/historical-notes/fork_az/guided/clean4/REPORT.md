time: 2026-12-10T11:34:39.170Z
source: agent-a95a99574eeb4e061.jsonl
(helper output, saved verbatim; not owner text)

# CLEAN4 report (2026-12-10, 10:24 to 12:34). Plain words.

I could not write clean4/REPORT.md ("Write refused"), so this message is the full report. Please save it into fork_az/guided/clean4/REPORT.md.

I wrote the pass lines first (clean4/PASS_LINES.md, 10:30). One check was added later, at 11:15, and the reason is written in that file. Checkpoints are in progress.md. I added three milestone lines to MASTER.md section 6. Nothing is running now.

## Short answer
- **The trusted part did NOT reach 0.1%.**
  - I audited 2,900 more trusted pieces against the original packages and **8 were wrong**.
  - Honest upper bound: **0.38%** (0.48% pessimistic).
  - CLEAN3 found 0 wrong and gave 0.19%. Finding real errors made the bound worse.
- **The 8 wrong pieces:**
  - 1 real difference: string-kit `unicode.width` on a flag emoji. The original says 2, the stored piece says 4.
  - 7 were "stored piece over 2 s on one long input, the original not". I timed both sides again, 3 rounds: they take the same time. So these are most likely timing flukes in my audit. They still count, because a found error is never dropped.
  - Even if only the 1 real one counted, the bound would be 0.125%. That is still above 0.1%.
- **Twin claims are worse than we thought:**
  - On the full adversarial set, **64 classes split (35 of them new)**.
  - **107 pieces (0.78% of the store)** are the odd one out in their class.
  - The twin claims of 1,023 pieces are now dropped.
- **Hidden state is real but small:** **110 pieces (0.81%)** depend on the locale, on earlier calls, or change builtins. All 110 are quarantined. Time zone: 0 pieces.
- **The silent 14%:** only **16%** of them get an outside witness.
- **Owner's 0.01% line: FAIL, still far.**

## Pass lines
| line | result | verdict |
|---|---|---|
| T1: all twin classes checked (>=99% full), split list written, claims dropped | 1,205 of 1,210 classes full (99.6%) | **PASS** |
| A2a: honest bound <= 0.1% | 0.38% (8 wrong) | **FAIL** |
| A2b: pessimistic bound <= 0.1% | 0.48% | **FAIL** |
| A2c: owner's 0.01% | — | **FAIL** |
| E1: >=95% of pieces get a full hidden-state result | 13,604 of 13,653 (99.6%) | **PASS** |
| E2: known lastIndex case (c0002/249) is caught | **missed by the planned checks**; caught only by the check added at 11:15 | **FAIL** as planned |
| E3: every failing piece removed from the trusted part | 110 quarantined (97 of them were trusted) | **PASS** |
| O1: >=25% of silent pieces get an OUTSIDE witness | 16.0% (64 of 400) | **FAIL** |
| owner's 0.01% (step 5) | not reached | **FAIL** |

## Step 1: adversarial set on all twin classes
Every class with 2+ delivered members was run on:
- all 1,891 adversarial strings, including the very long ones;
- the literal strings from every member's code.

| | count |
|---|---|
| classes checked | 1,210 (1,205 full, 2 partial, 3 no result) |
| classes split | **64** (35 NEW: CLEAN2 and CLEAN3 did not find them) |
| members of split classes | 951 |
| odd-one-out pieces | **107** = 0.78% of the store (83 inside trusted-2) |
| classes that differ only by a time-out | 17 (not counted as split) |

New splits include:
- html unescape (classes of 20 and 26 members)
- stripTags, titleCase, isEmail, singularize, toBase64
- toUpper (52 members)
- parseFloat-like functions
- an md5 / "environment hash" class

The full list is in `out/an_twin.txt` and `out/twin_split_clean4.json`.

## Step 2: 2,900 more audits of the trusted part
- **Method:** same as CLEAN3: adversarial strings, strings built from the piece's own code, and 1,000 new random strings, run against the original package under node --permission.
- **Packages:** 1,344 fetched; all tarballs deleted afterwards.

| result | pieces |
|---|---|
| match | 2,871 |
| original silent | 12 |
| no result | 9 |
| **wrong** | **8** (1 differs, 7 slow on one input) |

| bound for the trusted part (CLEAN3 step-4 method) | effective clean audits | wrong | upper 95% |
|---|---|---|---|
| honest | 3,761 | 8 | **0.38%** |
| honest, pessimistic | 3,000 | 8 | **0.48%** |
| naive (as if checks were perfect) | 5,966 | 8 | 0.24% |
| only the 1 real difference (for information, not the verdict) | 3,791 | 1 | 0.125% |

- **A trap I avoided:** if I remove the 8 wrong pieces and count again, the bound looks like 0.08%. That is not honest. Removing them fixes only the pieces I checked, not the unchecked ones.
- **The "slow" rule needs a fix:** it gives false alarms. Before calling a piece too slow, it must time both sides again.

## Step 3: hidden state and environment
Every delivered piece ran on 999 inputs, in these ways:
- each input called twice in a row;
- all inputs in reverse order;
- mixed with 30 other pieces;
- compared with CLEAN3's run in another process;
- before-and-after snapshot of the builtins;
- two time zones (Pacific/Kiritimati, America/Los_Angeles);
- locale tr-TR (forced inside the sandbox; the LANG setting has no effect on Windows);
- "aborted call" run, added at 11:15: before each input, the piece is called with values that make it stop part-way.

| reason | pieces |
|---|---|
| locale (tr-TR gives other answers, e.g. toLocaleUpperCase) | 94 |
| changes builtins or globals | 11 |
| result changes after an aborted call | 3 (the lastIndex control c0002/249 and 2 @formkit/tempo pieces) |
| result depends on other pieces run in between | 2 |
| repeat / reverse order / other process | 0 |
| time zone (both zones) | 0 |
| **total quarantined** | **110** (0.81%; 97 were trusted) |

What the 11 builtin changes are:
- 3 pieces pollute `Object.prototype` when the input is `{"__proto__":...}`: tyqs parse, ipchecker map, @aws-lite mock.
- 5 stemmers write a global `stem` and overwrite each other. This explains CLEAN3's wrong Russian stemmer (c0073/92).

I found and fixed a bug in my own check before taking the result: NaN !== NaN first flagged every piece as "changes builtins".

## Step 4: oracle for the silent 14%
- **Sample:** 400 random silent pieces, none audited before.
- **Typed values:** original vs stored on 85 + 50 typed values.
- **Package tests:** each package's own test files ran 3 times (with the original, the stored piece, and a broken stand-in), through a small jest/mocha/chai stand-in, under node --permission.

| witness | pieces of 400 |
|---|---|
| typed values: original informative and equal | 55 |
| package tests: pass with original and stored, fail with broken | 5 |
| original now informative on the new strings, and equal | 8 |
| **outside witness (any of the above, no counter-evidence)** | **64 = 16.0%** (about 309 [242, 386] of all 1,932) |
| LIFT1 IR exact (an internal check, not an outside one) | 193 (only 61 give 3+ different answers) |
| outside witness OR IR exact | 224 = 56% |
| counter-evidence (differs from the original, or a test fails) | **0** |

Why the tests helped so little:
- only 44 of 400 packages ship test files;
- in 22 of those, the function could not be swapped (ESM or frozen exports).

## Step 5: self-proving loop (estimate, not tested)
- **Three methods agree** (original, interpreter, LIFT1 IR exact) and the piece is stable across environments: **5,435 pieces = 39.8% of delivered** (36.5% of the whole store).
- **Trusted part now:** 10,495 pieces = 76.9% of delivered.
- **Why sampling cannot reach 0.01% here:** it needs ~30,000 clean audits, and the trusted part has only 10,495 pieces.
- **What it would take instead:** a census of every trusted piece, with checks that catch at least **77.6%** of the faults today's checks miss. Today they catch 75.6% (low end 62.8%). This math assumes each fault is caught on its own chance, which is optimistic.

| what | cost (one worker, no money) |
|---|---|
| census of all 10,495 trusted pieces vs originals | about 6 h (measured: 2,900 in about 95 min) |
| fix the slow rule (re-time both sides) | small; otherwise about 0.25% false alarms |
| better inputs for the faults the old checks miss (0.756 → above 0.78, better above 0.95) | unknown; one idea is LIFT1's difference finder per function |
| twin claims at 0.01% | needs proofs, not samples (LIFT1 proves only 4-6% of twins) |
| silent 14% | still no oracle for about 84% of it |

## Files (all in fork_az/guided/clean4/)
- **Lines, progress, report:** PASS_LINES.md, progress.md, REPORT.md (to be saved from this message).
- **New trust file `trust_clean4.json`** (prove2/ and clean3/ unchanged):
  - levels: W2 10,495 / W1 2,781 / W0 259 / Q 1,218 / **Q4 118** (110 environment + 8 audit);
  - twin_claim_drop (1,023 pieces), twin minority (107 pieces), extra witnesses.
- **Code by step:**
  - step 1: twin.js, twin_run.py, an_twin.py
  - step 2: aud_run4.py, an_aud4.py, slowchk.js, slow_run.py
  - step 3: env.js, env_run.py, an_env.py
  - step 4: aud_sil.py, tst.js, shim.js, shim_chai.js, an_sil.py, an_lift.py
  - step 5 and trust file: an_loop.py, mk_trust4.py
- **Tables (in out/):** an_twin.txt, an_aud4_final.txt, an_env.txt, an_sil.txt, an_loop.txt, aud_slow.jsonl.
- **Safety and resources:**
  - Third-party code ran only under node --permission: read only, no child processes, cleared environment, no network.
  - BelowNormal priority, at most 2 jobs at a time (each a Python driver plus 1 node worker).
  - All tarballs deleted. Disk C: 113 GB free.
  - Outside clean4/ I changed only MASTER.md (3 lines).
