# ALGO1 export: "algorithm landscape" dataset (for LEARN1). Updated each round; this copy = end of round 3 (2026-12-08).
Plain text files, no code needed. Every variant is a program that gives EXACTLY the behaviour of its behaviour id. Join on `behaviour` / `variant`.
Tiers: V0 = generator output equals the target table. V1 = the STORED TEXT was re-parsed by a second, separate scalar interpreter (row by row / input by input) and equals the target on the COMPLETE domain (so it is a proof, not a sample). V2 (world B) = wide judge at 16 and 32 bit (plurality / minority label, see below). R0 (real pool) = equal on 1863 probes only, NOT a proof.

## World A: boolean, 6 variables (x0..x5), ops not / and / or / xor, constants F, T
- A_behaviours.csv: behaviour (A + 64-bit truth table hex; bit r of the table = output for row r, where bit i of r is the value of x_i), min_tree_size (EXACT minimum number of tree nodes, from the exhaustive table), n_found_raw_union (how many distinct D2 variants were found, before the export cap), n_verified_exported, n_d3_shapes_exported, round.
- A_variants.jsonl: variant id (V + sha1 of D2 canonical text), behaviour, text (s-expression), methods (which generators found it: enum, decomp, lawsat, mapelites, construct), tiers. Export cap = 100 per behaviour (diverse: one per shape first).
- A_tight_variants.jsonl: the EXHAUSTIVE set of all irredundant D2-distinct programs with <= 8 nodes for every target (no sampling), with `size`.
- A_signatures.csv: d1_hash (AC-canonical text: and/or/xor flattened and sorted), d2_hash (D1 after removing double negation), d3_hash (D2 with variables erased = shape), op counts.
- A_costs.csv: tree_size (nodes), depth, dag_nodes_leaves_shared (unique nodes incl. leaves), dag_ops (unique operator nodes), tree_ops.
- A_traces.csv: trace_hash (sha1 of the post-order list of (op, value-on-all-64-rows) = the execution trace), trace_set_hash (the set of intermediate behaviours, order free), n_distinct_intermediate.
"Irredundant" = no node equals the behaviour of one of its children, no constants inside, no two equal children. This removes padding like (or x x).

## World B: 8-bit unary integer functions (behaviour = 256 outputs)
- B_behaviours.csv: behaviour (B + sha1 of table), table_hex (256 bytes), min_sl_ops (smallest straight-line program found), n_verified_variants, n_classes, classes.
- B_variants.jsonl: text formats (all executable by wb_gen.interp):
  `sl (sexp over x)` straight line DAG; `lsb|msb c0 F | G` fold over the 8 bits from low or high end, F over s (state), b (bit), i (index), G over s and x; `rec c0 F | G` recursion on x>>1 (stops at x=0, so it does a variable number of steps); `dc h g16` divide and conquer on nibbles, f(x)=h(g(x>>4), g(x&15)); `tab2 h T1 T2` two 16 entry tables; `tab` full 256 table.
  tiers include V2 wide label: `w16:plurality|minority` = whether the variant, run at 16 bit with literal constants, agrees with the most common 16-bit behaviour among the variants of this behaviour. Minority means the variant is only 8-bit correct in the way it generalises (not wrong at 8 bit).
- B_costs.csv: steps at widths 8, 16, 32 (op count x iterations; table = 1 lookup; dc/tab2 only exist at 8 bit), class.
- B_traces.csv: hash of the value trace on inputs 0, 1, 0x5A, 0xFF. B_signatures.csv: shape hash (bracket skeleton + operator multiset) and kind.
Shift rules (saturating vs masked): world B only has constant shift amounts below the width, so both rules give identical results; that check is empty here.

## R_real_classes.jsonl (real pool, g2 units, read only)
Behaviour class = identical fingerprint row over 1863 probes (tier R0, weak). Units kept are structurally different (3-gram token Jaccard distance >= 0.5, identifiers erased). Non-trivial rows only (>= 8 distinct probe values). NOT verified equal beyond the probes: hand check shows some pairs differ on unprobed inputs.

## Stores
fork_az/guided/algo1/store_A (store1 format: unit = variant text, class = behaviour, 8 probes = bytes of the truth table), store_B likewise (256 probes). verify_full passes.

Note: A_tight_variants.jsonl overlaps A_variants.jsonl (6,772 variant ids appear in both); use `variant` as key.
