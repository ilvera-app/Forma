# M9 pass lines (written BEFORE any final run; never changed after)

Baseline = thinker2 (M8), same 45 s cap, same big 40 and buckets (24 programs each), 0 WRONG:
- learned-only (hand inverse OFF): big40 10, h3-11 21, h12-25 9, h26-40 3
- combined: big40 19, h3-11 22, h12-25 12, h26-40 10

Each part is measured alone (all other M9 parts off), learned-only, big 40, 45 s:
- PA binders alone: learned-only big40 >= 12
- PB root statements alone: learned-only big40 >= 12
- PC pass-through fix + E47 reranker alone: learned-only big40 >= 12
Together (A+B+C):
- PT1 learned-only big40 >= 15
- PT2 combined big40 >= 22
- PT3 combined buckets: h3-11 >= 22, h12-25 >= 12, h26-40 >= 11
- PT4 learned-only buckets: h3-11 >= 21, h12-25 >= 11, h26-40 >= 5
Always:
- PW WRONG = 0 in every run (loop3fix-style judge: judgeFinal).
Size test:
- PD d=128 thinker, same data, same steps, same seed, table-only eval: CUT joint top-1 on pooled held-out H >= d=64 + 2 points (d=64 re-measured with the same command).
Words: PASS only if met as written. A line not run = FAIL. No "partly".
