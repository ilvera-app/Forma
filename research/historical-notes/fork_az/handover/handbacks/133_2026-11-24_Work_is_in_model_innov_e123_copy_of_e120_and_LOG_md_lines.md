time: 2026-11-24T22:35:49.909Z
source: agent-ac42458261140ed87.jsonl
(helper output, saved verbatim; not owner text)

Work is in model/innov/e123 (copy of e120) and LOG.md (lines E123-E126). Every run below had WRONG 0.

I stopped at roughly one hour, not the full two. The last results and the E126 numbers were not sent to "main" by message, only logged. Earlier messages sent: E123, E124 and E125.

Setup for all runs: no pool, CUTINV, LEAFS, DECMAX=200, call head head2.npz. "12 layer" is the 12-project set with 186 roots. "Check set" is 15 projects with 274 roots.

**New LOG lines**
- **E123 (positive):** a new lcat split cut without the pool. It is enabled by env LCATCUT=1 and implemented as `tryLcatSplit` in `e123/ts/srv.ts`. For a proposed lcat with two children, it splits the output list into "all but last" and "last".
  - The prior comes from the E122 log, where 74 of 100 true interior pool splits are "all but last". It is a hand rule, not a trained net.
  - 12 layer projects: 126 right -> 130 right (133 built).
  - Check set: 163 right -> 182 right (185 built).
  - Trying more split points (LCATMODE=all) gave the same 130.
  - About half of the lcat cuts in the pool log are degenerate (a child equals the parent, or one child is empty). So the log undercounts how much real splitting there is.
- **E124 (negative):** call cuts by inverting f.
  - `callInvCol` queries the true body of each earlier callee with matching return type. For each row it finds a value from generators built from the inputs, with a greedy cover. Enabled by CALLCUT=1.
  - On top of E123 (130 right): 127 right, or 128 right with the single-generator rule (CALLCLEAN=1).
  - The children take roots away from the decoder, which already handles the clean call cases. Off by default.
- **E125 (negative):** CPU distillation on the 564 usable no-call pairs from even projects (cl122), with replay.
  - Test: 6 held-out odd projects, 88 roots. The base net gets 60 right.
  - Four fine-tune settings gave 61, 58, 56 and 56. The best is +1, which is noise.
  - The call pairs and the call head were not retrained, so those parts are untested.
- **E126 (noise):** at the end of the E123 run 54 concepts are still open: 40 num, 7 bool, 5 list num, 2 str.
  - They are mostly special-case numerics, such as "empty list gives a constant, otherwise something else".
  - An if-cut tried with no proposal (IFCUT=2): the unrestricted version fell to 70 right. With IFAFTER=4 it gave 131 right at 211 s against 102 s, so +1 for double the time.
  - The remaining gap is mostly hard num leaves, not cut shapes.

**Top 3**
1. The lcat split cut (E123) is the one clear win: +4 on the 12 projects and +19 on the check set.
2. Call-inversion cuts and CPU distillation both gave nothing at this size. I would not spend more on either without a bigger change, such as a call-aware distillation set.
3. The next lever is the remaining num leaves (the 40 open ones). Candidates are better leaf decoding of empty and NaN special cases, or a proposer that proposes `if` more often.
