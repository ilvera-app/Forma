time: 2026-11-23T21:04:39.072Z
source: agent-a281beacac75fe5f4.jsonl
(helper output, saved verbatim; not owner text)

innovspeed report. I stopped after 4 experiments, not the full 2 hours, because the early-stop result was the big one. Folder: C:\Users\ilver\Desktop\AI\toyworld\innovspeed (copy of speed1; paths changed to innovspeed; nothing else touched). LOG.md is in that folder.

BASELINE (1 core, quick bench = 10 programs per bucket, fixed MS=100000000 BUDGET=1500, config base)
- Small (size 3-11): 6/10 built right. Median 0.32 s per built program. The 3 failures with checks left each burn the full budget, 40-42 s. About 36 checks/s (about 28 ms per check, about 34 network passes per check).
- Mid (12-25): 4/10 built right. Median 5.2 s per built program. Failures take 28-56 s. About 39.5 checks/s.
- Total wall time for the 10 programs: small 125 s, mid 209 s. Per solved program, counting the time wasted on failures: about 21 s small, about 52 s mid.
- LLM comparison (rough guess, no source): a small function is about 100 tokens at 50-100 tokens/s, so about 1-3 s. A mid function is about 300 tokens, so about 5-10 s. So when we succeed we are about equal to an LLM (small 5x faster, mid about equal). Counting the failures, we are about 10x slower per success.
- Distance to 10,000x: 10,000x faster than an LLM means about 0.2 ms per small function. We are at about 300 ms on solved ones, which is about 1,500x too slow. On the whole set it is far worse, about 100,000x too slow.
- Time profile of a failing program: network layers 1-3 about 60% of CPU, key making, encoding and garbage collection about 15%, the rest small.

LOG (id | idea | speed-up | identical? | keep/drop)
- E1 | network layers do 4 inputs per pass, same order and same float rounding | 1.26x small, 1.20x mid (36 to 46 and 39.5 to 47.3 checks/s) | identical, 0 of 20 programs differ | KEEP.
- E2 | same, 8 inputs per pass | 1.19x and 1.20x, no better than 4 | identical | DROP.
- F1 | give up earlier, BUDGET 1500 to 400 | wall 125 s to 31 s small (4.1x), 209 s to 58 s mid (3.6x) | CHANGES RESULTS: built 6/6 and 4/4 same as base, WRONG 0, only the failures stop sooner (3 and 5 programs differ) | KEEP as an option.
- F2 | tiered budget, small 40, mid 320 | wall 125 s to 6.4 s small (19.5x), 209 s to 50.6 s mid (4.1x) | CHANGES RESULTS: built 6/6 and 4/4 same, WRONG 0 | proposal only.
- Evidence for F1 and F2: in all saved runs, solved programs needed at most 311 checks. Small ones needed 20 or fewer, mid ones 17-293. Nothing was solved between 311 and 1500. The catch is that this rests on only 10 programs per bucket (b3 has 2 solved with max 295, from older saved runs). It needs a full 40-per-bucket check, including b3 and b4, before anyone trusts it. I did not try a learned or progress-based early stop.

TOP 3 SPEED IDEAS and honest total
1. Fail fast (smaller or tiered check budget, maybe a "no progress" stop). About 4-20x on total wall time because failures dominate. It changes results only if some hard programs need more than 400 checks, which is unproven.
2. Network faster. E1 gives 1.2x for free (identical). A WebAssembly version could give another 2-3x. It could stay bit-identical if the f32 round is applied after each add, as E1 does. Still to do: batching network passes across candidates, a smaller or distilled picker, and a shared cache of sub-wish answers across programs.
3. Fewer network passes per check. There are about 34 per check; cap the candidates that get scored (the cap is 40 now) and make the keys and encoding cheaper (about 15% of time).
Together, I estimate 10-30x on the whole quick bench. Of that, 1.2x is proven identical, and the rest depends on idea 1, which is still unproven on bigger sets. Solved-program latency would improve only about 2-4x, from about 0.3 s to about 0.1 s. That is still about 500x short of 10,000x, so the gap needs a different approach, not tuning: search with far fewer checks per program.
