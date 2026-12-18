time: 2026-11-28T16:42:00.457Z
source: agent-ab38f321178d9bfcf.jsonl
(helper output, saved verbatim; not owner text)

GC5 result: rules checked by running. I could not save REPORT.md (writing it was blocked), so the full report is here.

**Short answer**
- **Arm c (Qwen picks the rules):** finds **3/16**, false alarms **13/159**. The pass line was at least 4/16 with at most 10/159. It **failed on both**.
- **Arm a (all rules, no learning):** finds 9/16, false alarms 133/159.
- **Arm b (keyword pick):** finds 8/16, false alarms 57/159.
- **Score finds − alarms (paired, 175 functions):** c − a = +114 ± 7.2, c − b = +39 ± 7.0, b − a = +75 ± 6.7. So "c beats a by more than 2 SE" passed. But c wins only by dropping alarms. It finds 6 fewer bugs than a.
- **Clean code:** I looked at all 280 claims on clean functions. None is a real bug in normal use: 150 are bad behaviour on junk input, 130 are noise (the rule does not fit the function).
- **Compared with gc4:** the twin finder found 0/16. Checking rules by running reaches 9/16 when all rules are used. The hard part is now picking which rules a function should obey, and the 0.5B model is weak at that.

| arm | finds /16 (± SE) | false alarms /159 (± SE) | mean node calls |
|---|---|---|---|
| a, all rules | 9 (0.124) | 133 (0.029) | 85 |
| b, keywords | 8 (0.125) | 57 (0.038) | 22 |
| c, Qwen 0.5B | 3 (0.098) | 13 (0.022) | 8 |

- **Budget:** 200 node calls per function, the same for every arm. It was never used up.
- **Threshold:** tau = 3.54. It was fit only on bm1 T4 TRAIN (100 functions, run as shown code and as intended code). On that set:

| arm | false alarms | planted bugs found (of 50) |
|---|---|---|
| a | 97 | 8 |
| b | 21 | 1 |
| c | 5 | 1 |

- **Model signal:** it is weak. On T4 train the model's average score for a rule is about the same whether the rule fits the function or not. For the "rejects junk around a valid value" rule it is even backwards.

**Every find (judged by gc4's judge)**
- **querystringify stringify (a, c):** {"":"v"} gives "=v", and parse turns that into {"v":""}. Real.
- **ngeohash neighbors (a, b, c):** for "zzzzz" (top corner) the list holds the cell itself plus duplicates. Real.
- **ngeohash encode (a, b, c):** the judge says find. c's claim is weak: it is encode(98) with the longitude missing. That is the real in1 bug (bad input gives a hash), but found by a rule that does not describe it. a and b find it properly: encode("abc", …) and encode(1000000, …) both give a hash.
- **tinyduration parse (a, b):** "P0.5YT0.5Mx" and "P0.5YT0.5" are accepted. Real.
- **jsonpointer get (a, b):** get(obj, "/constructor") returns Object, and get(null, "/01") crashes with a raw TypeError. Real.
- **ngeohash neighbor (a, b):** neighbor("z", [1,0]) returns "z" itself. Real.
- **leb128 decode, unsigned and signed (a, b):** the cut-short bytes [128] give "0". Real.
- **percentile (a, b):** percentile(1, []) gives undefined. The judge says find, but it was luck. My code read "@param {Array<Number>}" as "number", so the "throws on non-number" rule put [] in the list slot.

**Strict counts:** if the two lucky finds are removed, c finds 2/16, a finds 8/16, b finds 7/16.

**Missed by all arms:** compare-versions satisfies, fast-diff diff, jsesc, shell-quote parse and parseInternal, getPsValue, and querystringify's parse side. For shell-quote the round-trip rule was there, but no starting input held a bare "*".

**Wrong claims on buggy functions:** arm c made none. In arm a, 5 buggy functions got only wrong claims (null crashes, junk numbers); in arm b, 2.

**Claims on clean code (each labelled by hand)**
- **Junk input:** non-numbers where a number is meant, null passed to helpers (raw TypeError), lat/lon/percent out of range. Also two endless loops, both only on junk input: suncalc getSetJ and shell-quote matchAll with null.
- **Noise:**
  - math helpers are not meant to give the same result twice in a row;
  - f(0)=0 is fine;
  - lenient helper parsers, e.g. parseNum("6x") gives 6;
  - content-type lower-cases types on purpose;
  - range-parser needs its size argument;
  - error messages contain "-".
- **Arm c's 14 clean claims:** 9 noise, 5 junk. None is a real bug.

**A harness bug I found and fixed:** at first the leb128 signed round-trip looked broken. The cause was my code pairing the signed encoder with the unsigned decoder from the other file. I changed it to prefer the same file and reran the 4 leb128 functions. Run directly, signed encode/decode are correct.

**Limits**
- I wrote the rule list after reading the in1 and gc4 summaries. So it knows the kinds of bugs, but not the per-function facts or the bug inputs. This is said in PASS_LINES.md.
- Seeds are the examples plus the recorded input pool (rows equal to in1 bug inputs removed), plus the module's alphabet string. That alphabet is how "zzzzz" came up.
- The judge only knows in1 facts. A new bug could only show up in the hand check of clean claims, and none did.
- Every number above comes from my scripts. I looked at every claim line, not just the totals.

**Rules followed:** OMP 2 threads, Idle priority, one node plus one python at a time, call limits of 200 ms (2 s for the hang rule) and 400 s per process. No GPU, no network, nothing edited outside gc5/, no leftover processes.

Everything is in C:\Users\ilver\Desktop\AI\gc5\:
- PASS_LINES.md (written before any run)
- rules5.mjs (rule library and checker)
- run5.py, lm5.py, arms5.py, hand5.py
- loader4.mjs, codec.mjs, judge4.mjs (copied from gc4; the loader got one small helper added)
- out\summary.txt
- out\look_claims.txt (every claim)
- out\claims.json
- out\tau.json
- out\hand_labels.json
- out\checks_real.jsonl, out\checks_t4.jsonl
- out\lm_real.json, out\lm_t4.json
- logs\firstviol.txt
