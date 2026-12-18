time: 2026-11-28T19:58:21.626Z
source: agent-a65f545ed0c645ca1.jsonl
(helper output, saved verbatim; not owner text)

## GC6 result: FAIL on both pass lines

- **vf** (vector pick + filter) finds **0/16** real bugs, with 2/159 false alarms. The pass line needed at least 6/16 finds and at most 20 alarms.
- **v** does not beat its shuffled control. v minus vS on (finds - alarms) is **-0.94 ± 1.53**.

| arm | finds /16 (strict) | false alarms /159 | mean node calls |
|---|---|---|---|
| a: all rules (= gc5) | 9 (8) ± 0.12 | 133 ± 0.03 | 85 |
| f: all rules + filter (hand rule, no learning) | 5 (5) ± 0.12 | 72 ± 0.04 | 21 |
| f2: stricter filter, secondary | 5 (5) | 62 | 19 |
| v: vector pick | 0 | 5 | 16 |
| vf: vector pick + filter | 0 | 2 | 4 |
| vf2 | 0 | 2 | 4 |
| vS: shuffled control, mean of 50 | 0.08 | 4.1 | 7 |

The ± values are binomial SE as a fraction (finds/16, alarms/159). The counts are after the hand check.

Paired gaps on (finds - alarms):
- f - a: +57 ± 7.0
- vf - f: +65 ± 7.2

Both of these win only by staying quiet. Each arm loses finds too.

## The filter (f), a hand rule with no learning
- **What it is:** an input counts as normal only if each argument has the same shape as in normal use. Shape means the same type, numbers inside the range seen, string characters seen, and no empty value unless one was seen. The range margin m = 0 was chosen on T4 train only; all three m values scored about the same.
- **Normal use:** the 3 examples plus the library's own test calls and its calls to itself.
- **What it removed:** clean claims dropped from 280 to 106. About 113 of gc5's 150 junk claims and about 64 of its 130 "rule does not fit" claims went away.
- **Why 72 alarms remain:** the library's calls to itself are polluted. When an outer function got junk during recording, it passed that junk on to its helpers. So "abc" or 1000000 still looks normal for many helpers: `ensure_valid_lat`, `suncalc`, percentile's error builders. The remaining claims are mostly num_reject (35), anchored (18), idempotent (16) and range_reject (12).
- **Real bugs it lost:** querystringify empty key, ngeohash encode, and both leb128 decode functions. All four have no normal-use calls recorded. Their 3 examples are machine-made junk with the wrong types, so the filter threw away the real bug inputs.
- **What it still finds:** tinyduration accepts bad strings, jsonpointer `/constructor`, ngeohash neighbor returns itself, and ngeohash neighbors at "zzzzz".
- **One new find:** `getPsValue("", list)` silently gives undefined (the in1 fact pc.null_p). It only passed because the polluted pool has "" in that slot.

## Why the vector pick fails
In T4 train, the rules that catch the real bugs (own_keys, roundtrip, distinct) never even apply. anchored and trunc_reject never fire a true positive there.

Per rule on T4 train (true positives / false alarms):

| rule | true positives | false alarms |
|---|---|---|
| num_reject | 0 | 62 |
| null_clean | 0 | 45 |
| range_reject | 3 | 39 |
| idempotent | 3 | 13 |
| type_stable | 2 | 0 |
| not_self | 1 | 4 |

The setting chosen on T4 train only (k = 20 neighbors, true positives minus false alarms) can therefore really only pick type_stable. That rule finds nothing real and causes the 5 alarms. On T4 itself (leave-one-out) v got 2 finds and 1 alarm.

**Lesson:** T4 train does not hold the bug kinds of the real set, so neighbours there cannot teach which rules fit.

## Checks and honesty notes
- **Hand check:** every clean claim in every arm is labelled. gc5's labels were reused only where the function, rule and input are exactly the same. The 10 new claims were checked by hand: 7 junk input, 3 rule does not fit, 0 real bugs. Every find was looked at in `look_finds.txt`.
- **Strict count:** only gc5's lucky `percentile([])` was dropped (arm a goes from 9 to 8).
- **Pass lines changed after writing:** I added one amendment after building the normal pools and before any result: the secondary f2/vf2 variant. The pass-line filter itself was not changed.
- **Not run blind:** I had read gc5's find list as background before writing the filter.
- **No new checks:** gc5's recorded checks were reused as they were.
- **Embedding length:** 256 tokens, not jepa1's 128.
- **Rules kept:** Idle priority, 2 threads, one process at a time. No processes of mine are left running.
- **Status messages:** as a subagent I could not send them to the owner.

Everything is in `C:\Users\ilver\Desktop\AI\gc6\`. Start with `out\summary.txt`; the pass lines are in `PASS_LINES.md`.
- **Scripts:** `build6.py`, `shape6.py`, `embed6.py`, `arms6.py`, `hand6.py`
- **Outputs in `out\`:**
  - `choices.json`
  - `claims6.json`
  - `look_finds.txt`
  - `look_clean_all.txt`
  - `hand_labels6.json`
  - `hand_labels6_why.json`
  - `lucky.json`
  - `emb.npz`
