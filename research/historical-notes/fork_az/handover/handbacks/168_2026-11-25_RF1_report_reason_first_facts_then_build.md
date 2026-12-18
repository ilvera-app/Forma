time: 2026-11-25T16:22:42.893Z
source: agent-a5bc256c3e1a158fe.jsonl
(helper output, saved verbatim; not owner text)

# RF1 report: reason first (facts), then build

## Summary
1. I built 290 fact templates with a checker (`rf1/facts.py`), a fact proposer, and a decoder that takes the checked facts as input. I also added two fact-guided search steps: an input mask and an if-cut.
2. Fact proposer (P1): PASS. On 1500 held-out items, after proposing and checking, precision is 0.934 and recall is 0.880.
3. The proposer helps very little. The checker alone gives precision 0.925. On real concept tables both reach 0.976, and the proposer only lowers recall.
4. Sampling proxy (P2): FAIL. The fact net with guidance scores 0.557 against 0.537 for the control, +2.0 points. The line was +3.0.
5. Loop, 12 layer projects (P3): FAIL. The fact net got 164 right and the control got 162 (+2). The line was +4. WRONG is 0 for both.
6. Bigger loop sets: long30 gave 371 vs 368 (+3, meets P3b). A second 12-project layer set gave 184 vs 184.
7. Never-solved roots (P4): 17 roots solved only with facts and 12 solved only without. This meets the written line, but 5 net roots out of 816 is inside the noise.
8. Facts as net input lower the teacher-forced held loss (1.408 vs 1.434) but give almost nothing in sampling (0.541 vs 0.537).
9. WRONG is 0 in all 6 loop runs. Nothing was rounded into a pass.
10. Both nets are small (H512, 3 layers) and trained from scratch on 37k items. They are weaker than the f1 big net (proxy 0.537 vs 0.6175). The comparison is fair, but the absolute numbers are lower.

## What was built
- **Facts:** 290 language-free templates over a concept's inputs and outputs. The kinds are:
  - Output facts: range, sign, integer, non-empty, constant length.
  - Length relation to an input, and output-in-input (sub, super, prefix, suffix, element, permutation).
  - Depends-only-on x, independent-of x, monotone in x.
  - Piecewise at 0 or 1 (constant or identity on one side).
  - Edge-class constants (NaN, Inf, empty).
  - Output equals a derived column of an input (14 per input).
  - Output equals a function of two inputs (add, sub, mul, div, max, min, compare, concat).
- **Checker:** each fact needs enough row evidence. Facts that depend only on rows are checked on rows; fresh rows are held back to score precision.
- **Proposer:** an MLP that sees only the visible rows. Its inputs are the spec vector, the facts that hold on the visible rows, the facts that hold on the check rows, and which facts apply. It outputs P(true | passes the check).
- **Decoder with facts:** the same net with 290 extra input bits. In training, half the items get facts true on all 30 rows and half get facts checked on 20 rows, with 15% of bits dropped.
- **Guided search** (equal sample budget):
  - Input mask: if facts say "depends only on x" or "independent of y", half the samples use a mask that drops the other inputs; the other half are unmasked.
  - If-cut: for a piecewise fact, decode each side on its own rows and join as `if(x<t, A, B)`.

## Tables
Proposer, 1500 held-out items (true = holds on all 30 rows):

| Method | Precision | Recall |
|---|---|---|
| Facts that hold on the visible rows | 0.722 | 0.599 |
| Checker alone (20 rows) | 0.925 | 0.891 |
| Proposer >=0.5 plus check | **0.934** | **0.880** |
| Proposer >=0.9 plus check | 0.971 | 0.732 |

On the proxy's real held items, proposer plus check scored precision 0.911 and recall 0.866. Against the 7+ fresh rows only, precision was 0.879.

On 425 real concept tables from the loop (187 distinct concepts):

| Method | Precision | Recall |
|---|---|---|
| Visible rows only | 0.817 | 0.767 |
| Checker alone | 0.976 | 0.976 |
| Proposer plus check | 0.976 | 0.935 |

Sampling proxy (1000 held items, 250 per size bucket, K 96, R 4):

| Run | Correct | Buckets (<=4, 5-7, 8-12, 13-20) |
|---|---|---|
| Control, no facts | 0.537 | .848 / .684 / .392 / .224 |
| Fact net, proposed + checked | 0.541 | .832 / .700 / .400 / .232 |
| Fact net, checked only (no proposer) | 0.549 | .844 / .712 / .408 / .232 |
| Fact net, proposed + checked, with guidance | **0.557** | .840 / .712 / .432 / .244 |
| Control net plus guidance only | 0.533 | .860 / .672 / .388 / .212 |

- With guidance, the fact net solves 79 items the control does not, and the control solves 59 the fact net does not. That is about 1.7 standard errors.
- Guidance alone on the plain net gives nothing, so any gain needs the fact input.
- The if-cut won 4 items, and the control already solved all 4.

No-pool loop (WRONG was 0 in every run):

| Set | Roots | Control right | Fact right | Fact only | Control only |
|---|---|---|---|---|---|
| 12 layer projects | 186 | 162 | 164 | 5 | 3 |
| long30 (14 projects) | 420 | 368 | 371 | 9 | 6 |
| 12 other layer projects | 210 | 184 | 184 | 3 | 3 |
| Total | 816 | 714 | 719 | 17 | 12 |

## Pass lines (written before the final runs)

| Line | Required | Result |
|---|---|---|
| P1 proposer | precision >=0.90, recall >=0.60, and better than the checker alone | PASS (0.934 / 0.880; the proposer beats the checker alone by 0.9 point) |
| P2 proxy | fact net >= control +3.0 points | **FAIL** (+0.4 without guidance, +2.0 with) |
| P3 loop, 12 layers | fact >= control +4 and WRONG 0 | **FAIL** (+2) |
| P3b loop, long30 | fact >= control +3 and WRONG 0 | meets the line exactly (+3), inside noise |
| P4 never-solved | at least 3 more fact-only than control-only roots | meets the line (17 vs 12), inside noise |

## Five facts it reasoned, and how they guided the build
1. **Item `neg(x1)`.**
   - Facts: output is never positive, output equals -x1 on every row, output sign is opposite to x1, and slot 0 is ignored.
   - Effect: the net saw "equals -x1" and the mask dropped the other inputs. The fact run solved it and the control did not.
2. **Item `cat(":", x0)`.**
   - Facts: output is never empty, output is exactly one char longer than x0, and output contains x0.
   - Effect: the net leans to a concat that includes the input. Only the fact run solved it.
3. **Item `x0 - 3`.**
   - Facts: monotone up in x0, NaN in gives NaN out, and x1 is ignored.
   - Effect: the mask removed x1 for half the samples. Only the fact run solved it.
4. **Item `list [price, 100]`.**
   - Facts: output length is constant and the output is never empty.
   - Effect: the net picked a fixed two-slot list. Only the fact run solved it.
5. **Item `x/x`.**
   - Facts: for x>=0 the output is constant, at both thresholds 0 and 1, and NaN in gives NaN out.
   - Effect: the if-cut `if(x<0, A, B)` solved it. The control solved it too, so this adds nothing new.

Examples 1-4 are items the fact run solved and the control did not. Several of these wins may just be sampling luck, and the same runs also lost 59 items the control solved.

## Limits
- I did not use the f1 big net. The real 70k items have no stored rows, so facts cannot be computed for them. Both nets here are from scratch on 37k f2 items with rows, which is a fair pair but a weaker net.
- "True" means true on the 30 stored rows, not proven. The 20/10 check/fresh split gives a precision of about 0.88 against fresh rows.
- Not built: idempotent, involution, round trip and "undoes f". They need the function run on new inputs, and the loop gives only table rows. This is a proposal.
- The proposer adds almost nothing over just checking the rows. It would matter if checks were expensive (proofs or fresh runs).
- All differences are small. The loop's own run-to-run noise is about +-2 roots (BT1: 173 vs 171). I did not run a second seed for the proxy or the loop.
- Other jobs on the PC (`lay_base`, `lay_rest`) ran at the same time, so wall times are not reliable. I stopped one 58-project loop run of mine by mistake of STEP=1 and re-ran it with STEP=5. I killed only my own PIDs.

## Files
All in `C:\Users\ilver\Desktop\AI\rf1\`:
- `PASS_LINES.md`
- `facts.py`
- `prep_rf1.py`
- `rdata.py`
- `train_rf1.py`
- `propose.py`
- `rfsearch.py`
- `proxy_rf1.py`
- `runpx.sh`
- `checker.ts`
- `loopc/dec_rf1.py`
- `loopc/run14.py`
- `loopc/big.sh`
- `loopc/go_set.sh`
- `loopc/full_set.sh`
- `runs/nofact.pt`, `runs/fact.pt`, `runs/prop.pt`
- `out/px_*.jsonl`
- `out_prop_eval.json`
- `loopc/out/*.jsonl`
- `loopc/out/rflog_*.jsonl`
- `logs/`
- `data/rf1/`

## Re-run
1. Build the data: `python prep_rf1.py data/rf1` (about 3 min).
2. Train the two nets at the same budget (about 27 min each): `python train_rf1.py --out runs/nofact.pt --facts none` and `python train_rf1.py --out runs/fact.pt --facts mix`.
3. Train and evaluate the proposer: `python propose.py train` and `python propose.py eval`.
4. Run the proxy: `./runpx.sh NAME NET FACTS GUIDE`, for example `./runpx.sh x fact prop 1`. For the control use `./runpx.sh c nofact none 0`.
5. Run the 12-layer loop from `loopc`: `DECNET=<abs>/runs/fact.pt RF_FACTS=prop RF_GUIDE=1 bash full.sh TAG 5`. For the control use `RF_FACTS=none RF_GUIDE=0` with `runs/nofact.pt`.
6. Run the bigger sets with `bash big.sh NAME NET FACTS GUIDE`.
7. Set `OMP_NUM_THREADS=2` and use Idle priority, as the scripts do.
