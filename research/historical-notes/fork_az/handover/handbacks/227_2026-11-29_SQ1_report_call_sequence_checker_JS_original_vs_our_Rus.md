time: 2026-11-29T15:52:03.276Z
source: agent-add33d7bd3647b5bf.jsonl
(helper output, saved verbatim; not owner text)

## SQ1 report: call-sequence checker (JS original vs our Rust crate)

**Short answer: PASS.** Both lines in `sq1/PASS_LINES.md` (written before any run) are met.
- **Line 1 (at least 1 new real difference): met.** I found 2 new real differences. One is a Rust port bug in jsonpointer. The other is a bug in the JS original of jsonpointer. Neither is in the gc4, gc5 or e2e bug lists. A third new port difference (suncalc) is real but only shows on junk input.
- **Line 2 (0 false differences on 100 sequences over PROVEN functions): met.** 300 sequences over PROVEN functions (150 dynamic form, 150 typed form) gave 0 differences.

### What I built (all in `C:\Users\ilver\Desktop\AI\sq1\`)
- `snap/` is a frozen copy of the e2e crates and runtime, so pr3's edits do not move under us. I did not touch e2e, pv4 or cp1.
- `rust/` is one exe that holds all 19 crates. It reads one sequence per line. Values made by earlier calls flow into later calls as shared Rust values, so changes made to an argument and module state carry over. Each sequence starts with a fresh init. The step compare is the same rule as `jsrt::harness`. It also has typed wrappers for 51 PROVEN functions.
- `lib.mjs` holds the generator, the JS runner, the Rust runner and the shrinker:
  - Sequences are 2-20 calls over each library's exported functions. Arguments come from the recorded pool or from earlier outputs, parts of outputs, or arguments an earlier call changed.
  - The JS original runs twice (pinned clock and seed, then shifted ones). Steps that change between the two runs are dropped.
  - The shrinker removes steps by putting in the value each one handed on, then tests whether the last call alone still fails.
- `run.mjs` does the Rust-vs-JS check, `contracts.mjs` (2 calls) and `contracts2.mjs` (3 calls) do the JS round-trip check, `selftest.mjs` checks the checker, `onefn.mjs` replays one function's whole recording.
- Results are in `sq1/out/`: `run_pub.json`, `run_proven.json`, `run_proventyped.json`, `contracts.json`, `contracts2.json`, `selftest.json`.

**Checker self-test:** 1-call sequences rebuilt from recorded cases gave the same verdict as the e2e replay in every library. The only Rust failures were in functions e2e already marks not clean (percentile 1, shell-quote 23). The JS side reproduced the recording except for leb128 and 5 shell-quote cases; those use Buffer objects and function arguments the codec cannot rebuild, and the generator leaves such inputs out.

### (a) Rust port vs JS: counts per library
5,390 sequences, 5,246 compared, 55,718 steps compared, 56,678 arguments that came from earlier calls.

| library | exported fns | sequences | compared | steps | diffs | where |
|---|---|---|---|---|---|---|
| color-diff | 3 | 300 | 300 | 3234 | 0 | - |
| compare-versions | 6 | 300 | 300 | 3187 | 0 | - |
| content-type | 4 | 300 | 176 | 845 | 0 | - (124 too short after the Rust wire cut) |
| fast-diff | 1 | 300 | 300 | 3353 | 0 | - |
| jsesc | 1 | 300 | 300 | 3244 | 0 | - |
| jsonpointer | 3 | 300 | 282 | 2405 | 7 | set: NEW |
| kind-of | 1 | 300 | 300 | 3342 | 0 | - |
| leb128 | 0 (no Rust) | - | - | - | - | - |
| markdown-table | 1 | 300 | 300 | 3266 | 0 | - |
| minimist | 1 | 300 | 300 | 3392 | 2 | known |
| ngeohash | 12 | 290 | 289 | 2897 | 0 | - |
| parse-link-header | 0 (exported fn not in the Rust exe) | - | - | - | - | - |
| percentile | 1 | 300 | 300 | 3334 | 0 | - |
| querystringify | 2 | 300 | 300 | 3354 | 4 | known |
| range-parser | 3 | 300 | 300 | 3258 | 0 | - |
| shell-quote | 2 | 300 | 300 | 3371 | 0 | - |
| strip-json-comments | 1 | 300 | 300 | 3362 | 0 | - |
| suncalc | 6 | 300 | 299 | 3269 | 9 | getTimes: NEW (needs 2 calls) |
| tinyduration | 2 | 300 | 300 | 3290 | 0 | - |
| word-wrap | 1 | 300 | 300 | 3315 | 0 | - |

**Every difference, shortest sequence, hand label:**
1. **jsonpointer `set`, NEW, real port bug (7 sequences).**
   - Shortest: 1 call after shrink. The input object was built by earlier calls.
   - Clean repro: `set({}, '/a/2147483648', 1)`. JS works and returns undefined. Rust throws `RangeError: Invalid array length`.
   - Also `set({}, [124,10,9007199254740992,7,-433], 'v')`: JS returns undefined, Rust throws "Cannot read properties of undefined (reading '7')".
   - Cause: jsrt arrays cannot hold an index of 2^31 or more, and lose keys like 2^53.
   - All 906 recorded single `set` cases pass, so single-call replay never saw it.
2. **suncalc `addTime` then `getTimes`, NEW, real but junk input. Shortest: 2 calls; cannot be cut to 1, because it needs module state.**
   - Example: `addTime(true, <Date>, undefined)` then `getTimes(...)`.
   - A Date used as a time name becomes an object key. JS writes it in the PC's local time ("GMT+0100 (Central European Standard Time)"); Rust always writes UTC ("GMT+0000").
   - The run script tagged this "known", but only because getTimes already had 2 failing recorded cases. Those 2 are a different thing (a function passed as the date), so this one is new.
3. **minimist** `["--_.concat.constructor.prototype.y","123"]`: known (e2e already marks this function refuted). 1 call.
4. **querystringify** `querystring("constructor")`: JS gives `{}`, Rust gives `{constructor:""}`. Known (e2e refuted). 1 call.

### (b) JS original breaks its own contract across calls
- A flow (round trip, same result twice, or set then get) counts as a learned contract when it holds in at least 60% of trials and at least 8 times.
- 2-call search: 71 learned, 50 broken. 3-call search: 361 learned, 298 broken.
- I judged them by groups, not every row one by one.

**Hand labels:**
- **NEW, real bug in the original: jsonpointer `set(obj, "", v)` writes a key named "undefined".**
  - Example: `set({a:1}, "", 5)` gives `{a:1, undefined:5}`. A one-item array pointer does the same: `set(o, ['x'], 7)`.
  - "" is a valid RFC 6901 pointer for the whole document. The code's `pointer.length === 0` check, meant to stop this, can never trigger.
  - Found by the set-then-get flow (holds 38 of 60). Not in the gc4, gc5 or e2e lists.
- **Known:** shell-quote `quote(["*"])` gives `"\\*"`, and parsing that gives a glob instead of the plain text "*". This is e2e sq.roundtrip / gc4 isGlob.
- **Design choices, not bugs:**
  - content-type `parse` lowercases type and parameter names.
  - tinyduration "P0D" becomes "PT0S".
  - querystringify reorders number-like keys (plain JS object order).
  - leb128 encode/decode round trips within signed and within unsigned: 0 breaks.
- **Noise or junk (everything else):**
  - Junk inputs: lat over 90, strings where numbers go, Dates given as junk objects to suncalc.
  - Mixed pairs that are not inverses: signed with unsigned, decode_bbox_int with encode.
  - "Learned" contracts that only hold because junk always gives the same junk answer.

### Limits
- One codec gap could cause false "after" differences: huge sparse arrays and very large index keys are dropped on the JS side. Huge sparse arrays are now blocked from the Rust wire; none of the 4 differences above is of that kind.
- The generic 3-call search cannot wire ngeohash `encode(lat, lon, precision)` from `decode`'s output, because the precision has to come from the original string. So the real ngeohash round trip was not properly tested.
- The PROVEN check is a smaller sample: 10 sequences per library, about 100-200 steps each.
- I could not send status messages during the run.

Limits respected: one process at a time, Idle priority, OMP_NUM_THREADS=2, no GPU, no network. No leftover processes. `sq1/rust/target` is kept so the exe can be rerun.

