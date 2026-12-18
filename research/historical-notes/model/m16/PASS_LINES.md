# M16 PASS_LINES (learned tree decoder). Written BEFORE the final runs. Never changed after.
Unit = one held-out concept (held-out graph files 0-4, deduped, size <= 20 nodes of the full realisation, calls inlined). Eval set = fixed stratified sample (300 / 300 / 400 / 400 concepts in size buckets <=4, 5-7, 8-12, 13-20).
Realised = a candidate fits ALL table rows (<= 60) after the counterexample loop (start 6 visible rows, 4 rounds, +<=4 counterexample rows per round). Correct = realised AND equal to the true program on 150 fresh inputs.
Decoder: 96 samples per round (temperature 1, plus 1 greedy), 4 rounds. Enumerator: the existing size<=7 bottom-up enumerator (model/m13 enum.ts, loops allowed) in the same counterexample loop, same literals.
P1  Size 8-12: decoder correct share >= 2x the enumerator correct share AND >= 5% absolute (equal checks budget).
P2  Loop concepts (realisation has map/filter/fold), all sizes: decoder correct share >= 2x enumerator AND >= 5% absolute.
P3  Size 13-20: decoder correct share >= 2%.
P4  Overfit share = (fits table but wrong on fresh) / fits <= 10% (decoder, after counterexamples).
P5  Wrong-spec control (outputs rotated by 7 rows): decoder fits <= 2% of concepts.
P6  Spec use: decoder with the spec vector zeroed (no-spec ablation, a stand-in for an unconditioned token generator) is at most half of the decoder at sizes 5-7 and 8-12 (correct share).
Words: PASS only if met as written; otherwise FAIL. No "partly".
