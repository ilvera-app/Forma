time: 2026-12-10T09:24:08.606Z
source: agent-a126d12858589122c.jsonl
(helper output, saved verbatim; not owner text)

# CLEAN3 report (2026-12-10). Plain words.

I could not write clean3/REPORT.md ("Write refused"), so this message is the full report. Please save it into fork_az/guided/clean3/. The pass lines were written first, at 07:45 (clean3/PASS_LINES.md). I added two milestone lines to MASTER.md and kept clean3/progress.md updated.

## Short answer
- **Whole store:** after the quarantine, about **0.36% wrong** (CLEAN2 measured about 1%).
  - 0.07% is wrong against the original package.
  - 0.29% is broken twin claims that my new adversarial inputs found.
- **Trusted part** (two witnesses agree): **10,600 pieces, 77.6% of the store.** A fresh audit against the original found **0 wrong in 699**.
- **Honest upper bound for the trusted part: 0.19%** (0.25% pessimistic). A naive count gives 0.100%, but that is too kind (see step 4). So **0.1% is not yet reached, and the owner's 0.01% is far away.**
- **New checks:** they catch **98.7%** of real-code faults (old checks 94.7%). On hard faults: **54% → 89%**. On PROVE2's "huge input" family: **0 → 80 of 100**.
- **Twin claims are still the weakest part:** 26 more classes split, mostly on unicode (reverse on emoji, isAlpha, isUrl, isNumeric, isDigit).

## Pass lines
| line | result | verdict |
|---|---|---|
| S1: estimate <=0.5% and upper bound <=1.5% | 0.36%; upper bound 1.20% + 0.29% = 1.49% | **PASS, narrow.** If "no result" counted as wrong it would FAIL: 57 of 100 in the small weak group gave no result. |
| S2a: old+new catch >=97% of the faults the referee finds | 98.6% [97.5, 99.5] | PASS |
| S2b: new checks add >=+5 points | +4.0 (94.7 → 98.7) | **FAIL** |
| S2c: 0 false alarms on exact copies | 2 of 194 | **FAIL** |
| S3a: trusted part >=50% of the store | 77.6% | PASS |
| S3b: 0 wrong inside the trusted part | 0 of 699 against the original | PASS (twin claims counted apart: 30 pieces, 0.28%) |
| S4a: trusted part can claim <=0.1% | 0.186% (0.248% pessimistic; naive 0.100%) | **FAIL** |
| S4b: owner's line <=0.01% | — | **FAIL** |

## Step 1: quarantine and fresh audit
- **Quarantine A** has 106 pieces, written to a NEW file `clean3/quarantine_clean3.json`. Nothing in prove2/ was changed.
  - 95 twin-claim pieces: I reproduced CLEAN2's 70 split classes and 95 pieces exactly.
  - 11 slow pieces: the c0019 prime functions plus c0018/133 and c0120/80.
  - Delivered pieces go from 13,759 to 13,653.
- **Fresh audit:** 1,150 pieces from 705 original packages (about 130 MB of tarballs, deleted afterwards). All inputs are new:
  - 1,891 adversarial strings;
  - about 260 strings per piece built from its own code;
  - 1,000 new random strings;
  - 85 typed values (reported apart).

| group (store size) | audited | wrong | equal and informative | original silent | no result | rate [95%] |
|---|---|---|---|---|---|---|
| trusted-2 (10,600) | 700 | 0 | 694 | 5 | 1 | 0% [0, 0.53] |
| original agrees only (889) | 250 | 2 (slow) | 242 | 2 | 4 | 0.8% [0.1, 2.9] |
| original silent (1,932) | 100 | 0 | 2 | 97 | 1 | 0% [0, 3.6] |
| other (232) | 100 | 1 (differs) | 38 | 4 | 57 | 1% [0.03, 5.5] |

- **Weighted over the store: 0.07%** wrong against the original. The 3 wrong pieces are:
  - 2 too slow on one very long input. The limit is 2 s per call, so these may sit close to the limit.
  - 1 Russian stemmer tokenizer that differs from the original on Cyrillic (c0073/92).
- **Still no usable oracle for 14% of the store:** for 97 of the 100 "original silent" pieces, the original throws or gives fewer than 3 different answers.

## Step 2: stronger checks, tested on seeded faults
- **Seeded faults:** code mutants of 194 real pieces, plus one exact copy of each piece as a control.
  - 1,422 mutants ran; **843 are real faults** on strings.
  - 579 show no difference on any string. I read 16 of them: almost all are truly equivalent. 33 differ only on typed values.
- **The three input sets:**
  - **OLD:** exactly the ~4,900 inputs PROVE2 used for that piece.
  - **NEW:** adversarial strings (empty, whitespace kinds, unicode and surrogate pairs, number-like text such as -0, NaN, 2^31, 2^53, text up to 200,000 characters, magic keys like `__proto__`) plus strings built from the piece's own code.
  - **HOLD:** a referee only (conf1 + conf2 strings + 2,000 new random strings).

| faults | n | OLD | NEW | OLD+NEW |
|---|---|---|---|---|
| all real faults | 843 | 94.7% [92.1, 96.8] | 96.9% | **98.7%** [97.5, 99.5] |
| faults the referee finds | 808 | 97.5% | 97.0% | 98.6% |
| hard faults (OLD sees them on <=3 inputs) | 98 | 54.1% | 77.6% | **88.8%** |
| faults the referee misses | 35 | 28.6% | 94.3% | 100% |
| realistic bug models | 124 | 87.1% | 95.2% | 97.6% |

The realistic bug models are: ASCII-only trim or case change, `split('')` instead of code points, parseInt radix, `|0` instead of floor, `==` instead of `===`, and `\s` replaced by ASCII spaces.

| PROVE2 planted families (input-driven) | n | OLD | OLD+NEW |
|---|---|---|---|
| huge input | 100 | **0** | **80** |
| unicode | 100 | 94 | 96 |
| hash-sparse (1 hit in 1,500 to 24,000 inputs) | 100 | 39 | 68 |

- **Why CLEAN2 said "about half":** that number came from PROVE2's artificial families. On mutants of real code the old checks already catch 95%. The gaps are hard faults and long inputs.
- **Not tested:** faults that depend on state, locale, async or prototype pollution. They need environment checks, not new inputs.
- **The 2 control false alarms:**
  1. A timing flake on a 200,000-character input near the 1.5 s per-call limit.
  2. Real hidden state in piece c0002/249: a global regex `lastIndex` carries over between calls.
- **Small flaw in my setup:** mutant files got doubled line ends. This only matters for multi-line template literals, and affects all checks the same way.

## Step 3: two independent witnesses
- **Witness A:** the ORIGINAL package agrees (PROVE2 T2 "match", informative).
- **Witness B:** the DERIVE1 interpreter (my copy) reproduces the stored node answers exactly on all 999 fresh inputs.
- **They are not fully independent:** they get the same inputs, and the interpreter calls real V8 builtins.

| level | pieces | share of the 13,653 delivered |
|---|---|---|
| A | 11,489 | 84.2% |
| B | 12,502 | 91.6% |
| **A and B (trusted-2, "W2")** | **10,600** | **77.6%** |
| A only / B only / neither | 889 / 1,902 / 262 | |

- In 92 pieces the interpreter runs fully but disagrees with node, mostly on magic keys (`constructor`, `__proto__`) and `Math.random`. These are interpreter gaps, and those pieces stay out of W2.
- **Twin claims on a second input maker:** of 1,207 classes that were clean on the conf pools, **26 split on the adversarial set**. That leaves **39 minority pieces (0.29%)**, 30 of them inside trusted-2.
- The **new file `clean3/trust_clean3.json`** holds levels W2/W1/W0/Q and the list of classes whose twin claims must not be used.

**LIFT1, as you asked:**
- **As a third witness:** LIFT1's lifted IR is exact on 680 inputs for 5,280 trusted-2 pieces, so **38.7% of the delivered store has three methods agreeing**.
  - The IR disagrees on 49 trusted-2 pieces.
  - 2 of those 49 were in my audit and matched the original on all fresh inputs, so there the IR is wrong, not the store.
- **Its difference finder:** all 231 confirmed pairs are already outside my twin classes, so it adds **0 extra catches** on current claims. LIFT1's pairs come from the 680-input fingerprint, which the conf pools had already split.

## Step 4: statistics for trusted-2 (10,600 pieces)
- **Clean audits inside trusted-2** (distinct pieces, 0 wrong): CLEAN3 699 + PROVE2 audit-3b 2,288 + CLEAN2 138 = 3,125.
- **Naive bound:** 0.096% if every check were perfect; 0.100% with the measured catch rates.
- **Honest bound:** trusted-2 pieces already passed the old check, so any fault left in them is one the old check misses.
  - On such faults (45 seeded), the new inputs catch 76% (low end 63%). Random fresh inputs, which the older audits used, catch 44% (low end 32%).
  - That gives 1,606 effective clean audits and an **upper bound of 0.19%** (1,209 pessimistic, **0.25%**).
- **Twin claims:** at least 0.28% of trusted-2 pieces carry a broken twin claim. Only 999 inputs were tried, so this is a lower bound.

| target | what it takes |
|---|---|
| 0.1% with perfect checks | 2,995 clean audits (on this store: 2,530 of 10,600 pieces) |
| 0.1% honestly with the new checks | about 1,850 more clean adversarial audits of trusted-2 (~2-3 h, no money) |
| 0.01% with perfect checks | 29,956 clean audits |
| 0.01% on this store | at most 1 bad piece: check 8,230 of 10,600 (78%) with zero found **and** checks near 100% |

At 0.01% this means a census of almost every piece. The checks are not good enough for that yet: 89% on hard faults, state/locale/async not tested, and 14% of the store has no oracle.

## Next steps (proposals, not tested)
1. Stop using the twin claims of the 26 newly split classes, and run the adversarial set on all classes (a few minutes).
2. Audit about 1,850 more trusted-2 pieces with the new inputs, to get an honest 0.1% bound.
3. Add environment checks (call history and hidden state, locale, event loop). The `lastIndex` case shows hidden state is real.
4. Find an oracle for the 14% "original silent" pieces: package tests, or LIFT1's IR as a second exact program.

## Files (all in fork_az/guided/clean3/)
- **Lines and progress:** PASS_LINES.md, progress.md.
- **New trust files:** quarantine_clean3.json, trust_clean3.json.
- **Code:**
  - inputs and seeded faults: gen3.py, mutgen.js, mutrun.js, mut_drive.py, pv2_drive.py
  - store-wide runs: sw_run.py, dump.js, interp2.js (copy of DERIVE1), with nm/ (copy of acorn)
  - audit: aud.js, aud_run.py
  - analysis: an_mut.py, an_pv2.py, an_sw.py, an_aud.py, an_stats.py
- **Tables:** in out/ — an_mut.txt, an_pv2.txt, an_sw.txt, an_aud.txt, an_stats.txt.
- **Raw data:** in out/ — mut_main.jsonl, sw_node.jsonl, sw_interp.jsonl, aud_main.jsonl, twin_minority_gen2.json, lift_extra.json.
- **Outside clean3/** I changed only MASTER.md (two log lines). No other folder's data, no Lean kernel, no Ilvera OS.
- All third-party code ran only under `node --permission` (read-only, no child processes, cleared env, no network), at BelowNormal priority with at most 2 processes. Disk C has 114 GB free.

