time: 2026-12-10T14:23:10.776Z
source: agent-ab6e432f0f9163220.jsonl
(helper output, saved verbatim; not owner text)

# CLEAN5 report (2026-12-10, 12:35 to 15:22). Plain words.

I could not write clean5/REPORT.md ("Write refused"), so this message is the full report. Please save it as fork_az/guided/clean5/REPORT.md.

I wrote the pass lines first (clean5/PASS_LINES.md, 12:40). I made one change at 12:58 (stronger inputs, v2). The reason is written in that file. Checkpoints are in clean5/progress.md. I added 4 milestone lines to MASTER.md section 6. Nothing is running now.

## Short answer
- **Census done:** all 10,495 trusted pieces ran against their ORIGINAL npm package, with stronger inputs.
  - 10,437 got a full result (99.4%).
- **Wrong found: 1.** `@cospired/i18n-iso-languages toAlpha2`.
  - The original turns `'aar'` into `'aa'`. The stored piece gives `undefined`.
  - It is quarantined in the new file `clean5/trust_clean5.json`.
- **Trusted part after the census: 10,436 pieces.**
- **Error rate of the trusted part** (stored piece vs original, on strings):
  - normal estimate: at most **0.0096%** (at most 1 bad piece missed);
  - pessimistic: at most **0.019%** (at most 2 missed).
- **Owner's 0.01% line: FAIL.** The pass line judges the pessimistic value, which is 0.019%. That is about 2x away; before it was 38x.
- **Slow rule fixed:** CLEAN4's 7 "slow" pieces are **not wrong**. In the census, the fixed rule stopped 4 more false alarms of the same kind.
- **Stronger inputs:** on new seeded faults that the old check misses, they catch **0.947** (CLEAN4 used 0.756). The goal of 0.95 is **just missed**. On the widened set it is 0.951.

## Pass lines
| line | result | verdict |
|---|---|---|
| S1a: CLEAN4's 7 slow pieces judged again | 7 of 7 match on all inputs, at the same speed | **PASS** (0 of 7 wrong) |
| S1b: no false slow alarms on exact copies | 0 of 194 copies; planted slow pieces caught 2 of 2; planted near-the-limit pieces not called wrong 3 of 3 | **PASS** |
| S2a: >= 95% on CLEAN3's 45 faults | first version 30/45 = 0.667. 7 of the 45 are not real faults (time-out artifacts). On the 38 real ones: first version 30/38 = 0.789; second version 34/38 = 0.895 (tuned on these, so for information only) | **FAIL** |
| S2b: new held-out faults >= 90% | 36/38 = **0.947** (low end 0.843); widened 39/41 = 0.951 | **PASS** |
| task goal >= 0.95 | 0.947 | **FAIL, narrow** |
| C1: >= 90% of the trusted part fully checked | 10,437 / 10,495 = 99.4% | **PASS** |
| B1: pessimistic bound <= 0.1% | 0.019% | **PASS** |
| B2: owner's line, pessimistic <= 0.01% | 0.019% (normal estimate 0.0096%) | **FAIL** |

## Step 1: the slow rule
- **Old rule (CLEAN4):** if the stored piece took over 2 s on one input and the original did not, the piece was "wrong". One timing near the limit decided it.
- **New rule:**
  - time BOTH sides again on that input, in the same process;
  - 3 rounds, swapping which side goes first, 10 s cap;
  - wrong only if, in all 3 rounds, the stored piece takes over 2 s AND over 2x the slowest original time.

| check | result |
|---|---|
| CLEAN4's 7 slow pieces, full census check again | all 7 match. No time-out on either side. CLEAN4's own 3-round timing also shows the same speed. |
| planted: stored takes 3 s or never finishes; original fast or 1.9 s | caught, 2 of 2 |
| planted: 1.9 s vs 2.1 s; 1.98 s vs 2.02 s; original slower | not called wrong, 3 of 3 |
| 194 exact copies | 0 false alarms |
| inside the census | 4 pieces hit the old false-alarm pattern (one side just over 2 s on a 100,000 to 400,000 character input). Timed again: same speed, not wrong. |
| seeded faults | 3 slow faults confirmed as really slow (2 s to over 10 s, against under 0.5 s) |

- **Where the 7 pieces are now:** in trust_clean5.json as `Q4_rejudged_ok`. I kept them OUT of the trusted part; the owner may put them back.
- **Strict corner:** a piece at the 2 s edge on more than 5 inputs gets "no result", not "clean". This happened 0 times in the census.

## Step 2: stronger inputs ("NEW5")
- **Per piece, built from its own code:**
  - literals, their prefixes and suffixes, and neighbour characters;
  - numbers +1 and -1, and as lengths filled with emoji or accent marks;
  - characters from regex classes, the characters just outside them, the same character twice (finds a missing `g`), trailing junk (missing `$`), and upper case (missing `i`);
  - literals inside sentences, quotes and lines;
  - a random mix of the piece's own tokens.
- **The same for every piece (UNI5, 738 strings):**
  - flags, emoji joined into one picture, skin tones, keycaps;
  - accent marks, Greek final sigma, Turkish i, broken emoji halves;
  - special letters such as ß, ǅ, ﬁ, the Kelvin sign and long s;
  - unusual digits and spaces, right-to-left text;
  - unicode written in code form: `&#x1F600;`, `\u{...}`, `%F0...`, terminal colour codes.
- **The full census check (C5):**
  - CLEAN3's adversarial strings (1,891);
  - CLEAN3's code literals (260);
  - 1,000 new random strings (new seed);
  - UNI5 (738);
  - NEW5 (up to 900).

| seeded faults | n | old check (PROVE2) | CLEAN3 new (adversarial + literals) | C5 |
|---|---|---|---|---|
| CLEAN3's 45 (first version) | 45 | 0 | 27 | 30 (0.667) |
| ...of these, real (7 were time-out artifacts) | 38 | 0 | 27 | 30 (0.789); second version 34 (0.895, tuned) |
| **NEW held-out batch** (new seed, 192 new trusted pieces): all real faults | 975 | 95.8% | | **99.5%** |
| **held-out, faults the old check misses** (CLEAN3 definition) | 38 | 0 | 0.868 | **0.947** [0.82-0.99] |
| held-out, widened (any check finds the fault) | 41 | 0 | | 0.951 |
| held-out, only the outside referee finds it | 19 | 0 | | 0.895 |

**Honesty notes:**
- **CLEAN3's 0.756 was based on some false faults:** 7 of its 45 "faults" are time-out artifacts. All 7 mutants of c0036/74 differed only on one 200,000-character input; run again, nothing differs.
- **Only the held-out number counts:** I shaped the second version after seeing the 45.
- **2 held-out "catches" were also time-out artifacts:** checked again without a time cap, they show no difference. I removed them.
- **0 false alarms** on 192 + 29 exact copies.
- **The 2 held-out misses:**
  - `split('')` used instead of `[...s]` (it only shows on rare characters);
  - `/` changed to `*` (only the outside referee finds it).
- **What the rate cannot see:** it counts only faults that SOME check can see. Faults that no check sees are not in it.

## Step 3: the census
| | pieces |
|---|---|
| trusted part (CLEAN4) | 10,495 |
| never audited before / audited before | 4,521 / 5,974 |
| **full result** | **10,437 (99.4%)** |
| match | 10,436 |
| **wrong** | **1** |
| no full result: original too silent / crash / load error | 41 / 10 / 7 (level W2u, no longer trusted) |
| differences on typed values (claims are about strings; not counted) | 6 |

**The wrong piece: `c0075/78.js`, `@cospired/i18n-iso-languages`, `toAlpha2`**
- **Examples:** the original turns `'aar'`, `'AAR'`, `'abk'` into `'aa'`, `'aa'`, `'ab'`. The stored piece gives `undefined` for each. 12 inputs built from the code's own literals differ.
- **Cause: a bug in our piece extractor.**
  - It replaced the language table with a loose method, `([...])["forEach"]`.
  - When the code calls `codes.forEach(...)`, it runs on an empty object, so the table stays empty.
  - So every 3-letter code gives `undefined`.
- **Why older audits missed it:** random inputs are never real language codes. Only inputs built from the piece's own literals hit it.
- **Same pattern in the whole store:**
  - 133 pieces have a loose member like this.
  - Only this one is a loose ARRAY method.
  - The other 132 are object methods. Every one of them in the trusted part passed the census.

**Cost:** about 2 h 10 min with 2 workers. 2,740 packages were fetched, and all tarballs and work folders were deleted. Disk C has 110 GB free.

## Step 4: honest error rate of the post-census trusted part
**Method:**
1. The census found k = 1 wrong piece.
2. Each bad piece is caught with chance c. I take c from the held-out seeded faults.
3. I take the largest number of bad pieces F that still fits "only 1 found" (p >= 0.05).
4. Missed = F - 1. Rate = missed / 10,436.

| catch rate used | c | bad pieces at most | missed at most | rate |
|---|---|---|---|---|
| held-out, normal estimate | 0.947 | 2 | 1 | **0.0096%** |
| held-out, low end (pessimistic) | 0.843 | 3 | 2 | **0.019%** |
| widened, normal / low end | 0.951 / 0.854 | 2 / 3 | 1 / 2 | 0.0096% / 0.019% |
| CLEAN3's 45, first version (for comparison only) | 0.667 / 0.534 | 4 / 6 | 3 / 5 | 0.029% / 0.048% |

**What this number covers:** "the stored piece gives the same answer as the original on strings", for the 10,436 trusted pieces after the census.

**What it does NOT cover** (reported apart, unchanged from CLEAN4):
- twin claims: 1,023 pieces have their twin claims dropped, and 107 pieces are the odd one out in their class;
- hidden state and locale: 110 pieces quarantined in CLEAN4 (that check already covered every piece);
- the silent 14%: these are not in the trusted part.

**Assumptions:**
- Seeded faults behave like real faults.
- Each fault is caught on its own chance.
- Two 95% steps are stacked, so the joint confidence is about 90%.
- The real faults found so far were both caught by C5: string-kit width (by the adversarial strings) and toAlpha2 (by the code literals).

## What is left to reach 0.01% (proposals, not tested)
| need | why | cost (no money) |
|---|---|---|
| a tighter catch rate: held-out low end at about 0.95 or higher | with k = 1, the pessimistic count of missed pieces drops to 1, which is 0.0096% | about 300 held-out faults that the old check misses (about 1,500 mutated pieces); about 5-6 h with 1 worker |
| or: catch the 2 kinds still missed | `split('')` on rare characters, and plain arithmetic changes: add numeric inputs built from the code | small; then a new held-out batch |
| fix the extractor's loose-method bug at its source | it caused the one wrong piece | small: extract and check 1 piece again, and check the 132 look-alikes once more |
| twin claims at 0.01% | needs proofs, not samples | open |
| silent 14% | still no outside check for most of it | open |

## Files (all in fork_az/guided/clean5/)
- **Plan, progress, report:**
  - PASS_LINES.md
  - progress.md
  - REPORT.md: please save it from this message
- **New trust file `trust_clean5.json`** (prove2/, clean3/ and clean4/ files are unchanged):
  - W2 10,436: the trusted part after the census
  - Q5 1: wrong in the census, quarantined
  - W2u 58: no full census result, no longer trusted
  - Q4_rejudged_ok 7: CLEAN4's slow pieces, not wrong
  - all other levels as in CLEAN4
- **Code:**
  - inputs: gen5.py
  - census: aud5.js (check and fixed slow rule), aud_run5.py (driver; 2 workers share chunks), mk_samples.py
  - slow rule: ctl_run.py, syn_run.py, synth/
  - seeded faults: mut5.py, mutrun.js, mutgen.js, ls_miss.py, verify_long.py
  - analysis: an_mut5.py, an_census.py, mk_trust5.py
- **Tables (in out/):**
  - an_census.txt, an_mut5.txt
  - ctl_slow.jsonl, syn_run.log, verify_long.log
  - aud_census_A.jsonl, aud_census_B.jsonl, aud_slow7.jsonl
  - mut_held.jsonl, mut_old45.jsonl, mut_old45v2.jsonl
- **Kept apart:** v1partial_census_A.jsonl. These are the first 304 census rows, made with the first input version. They have 0 wrong and are not used.
- **Safety and resources:**
  - Third-party code ran only under node --permission: read only, no child processes, cleared environment, no network.
  - BelowNormal priority, at most 2 workers. Once, for about 1 minute, a third small check ran by mistake; I stopped it and its leftover node process.
  - All tarballs deleted.
  - Outside clean5/ I changed only MASTER.md (milestone lines).

