time: 2026-11-24T17:19:15.056Z
source: agent-adb76b3cde11a0693.jsonl
(helper output, saved verbatim; not owner text)

All four experiments (E93-E96) are done and logged in model/innov/LOG.md. None gave a positive result. I stopped after about 1.5 hours rather than the full 2, because all four are finished.

CPU rule kept: 2 threads, one process at a time. I did not touch r7, r8 or Ilvera OS. Code is in model/innov/e93, e94, e95 and e96.

**New LOG lines (numbers checked):**

- **E93, decoder before pool.** I changed the experiment. Ranking pool candidates by decoder probability saves nothing, because the pool is already built by then. So I ran the decoder first at every leaf and built the pool only if it failed.
  - Setup: copy of e92, same 14 long30 graphs (420 roots), default re-run in the same hour.
  - Wall time was 291 s for the default and 274 s for decoder-first. Pool generation went from 156 s to 132 s.
  - Built went from 319 to 288 and right from 307 to 276. WRONG was 0 in both.
  - The decoder accepted 83% of its first tries. Its per-project cap of 30 calls got used on easy leaves, and its python time (278 s vs 164 s) ate the saving.

- **E94, escalate by decoder confidence.**
  - I forced the size-4 pool after every decoder failure. Only 2 of 31 retries succeeded. In 29 of the 31, no decoder candidate fit even the visible rows.
  - So there is almost nothing for a confidence rule to find. Built was 318 against 319 for the default, with the same time.
  - Never escalating (ESC=99): built 311 against 319, not faster (wall 334 s, within the +-20% PC noise). WRONG was 0.
  - The E92 default (LAZY=3 ESC=5 CALLN=60) stays.

- **E95, learned naming.** Whole-repo held-out test (10 unseen repos, 475 concepts), using statements, kind and signature, no code.
  - Exact name: 0.6% for the best learned model (nearest concept), 1.3% for the signature-frequency baseline.
  - Token F1: 0.113 (ridge) against 0.083 for the baseline.
  - On the no-twin subset it is 0.055 against 0.029.
  - On held-out files with twins in train: exact 9.8% against 7.7%, token F1 0.259 against 0.157.
  - Only 69% of held-out name words exist in the training words at all.
  - The 10 examples are in e95/out.txt. Real `isFlowIndicator` gets "is", and `resolveYamlFloat` gets "key".
  - Cause: the statements are generic ("never fails", "result is a num") and carry no meaning words. Adding callee names did not help.

- **E96, learned module structure.** Clustering agreement with the real file layout, measured as ARI (1 = perfect, 0 = random).
  - By file: learned 0.117 on the 10 held-out repos, 0.119 over 37 repos. Random is about 0.
  - Call-graph components give 0.064 and 0.023.
  - By directory: learned 0.093, call-graph 0.020.
  - It is above random and above call-graph-only, but weak in absolute terms.
  - Call links added nothing on top of statement similarity.
  - Many repos (es-toolkit, date-fns, ramda) are one function per file, so there is little to cluster.

**Top 3:**
1. **Naming and module structure need a richer meaning input than the current statements.** The E95 and E96 signal is weak (exact name 0.6%, ARI about 0.1). Untested proposal: use table rows (behaviour), library concept names, or a model that reads the behaviour.
2. **Pool-gen cost is not reducible by the decoder.** It is a fallback that stays after the pool. Decoder-first lost 31 builds for 6% time. A size-4 retry after a decoder failure succeeds 6% of the time.
3. **E92 lazy pools stay the default.** E93 and E94 confirm that LAZY=3 ESC=5 CALLN=60 is near the best trade-off I could find. WRONG stayed 0 in every run.
