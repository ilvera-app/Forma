# STR3 pass lines (written 2026-12-08 BEFORE any STR3 number)
Question: if the real structure is put INSIDE the logic (interleaved scaffolds, flat chain, real helper calls, real functions as training programs with exact measured behaviour and inner traces), do the three product tests turn positive?
All gaps: paired bootstrap 95% over real families (real) or behaviours (exact world). Real eval data (725 typed functions, 183 questions + pool, picker pieces) never trained on, and no training function from the same family, no equal source text, no equal non-trivial behaviour.
## F: form (steps 1/2)
F1 report nodes (mean/median), depth median, label JS-distance, shape distance vs real G2 T1+ string-domain units: str2 wrapper scaffold vs str3 interleaved.
F2 "gap closed": node median within 25% of real (22 -> 17..28) AND depth median <= 7 (real 6; str2 had 8) AND label distance <= str2's .096 AND shape distance at least 50% lower than plain (<= .046).
F3 every stored program: behaviour from Python step semantics (with real helpers tabulated by node) == behaviour from node on the whole program, on all 1,381 inputs. Wrong must be 0 (failures dropped and counted).
## X: exact world
X1 on held-out behaviours, interleaved test form, trained net must reach MRR >= str2 wrapper-trained net on the same test form (no drop more than 0.03).
## T: real transfer (verdict needs T1 AND (T2 or T3 or T4))
T1 zero-shot output features on the 725 real functions (minus those whose family is in the real training programs): best str3 arm gain over majority > 0, CI above 0, AND beats str2-wrapper arm by >= +0.02 (CI above 0), and beats plain, shuffled arms.
T2 183 questions: fusion with raw >= +0.02 (CI above 0) over raw (.346); on top of raw+Qwen3 >= +0.01 (CI above 0); net vector beats untrained.
T3 real guesser (throws + identity), 3 seeds: pretrain + exec beats exec-only by >= +0.01 on both heads, CI above 0, in >= 2 of 3 seeds.
T4 picker (T1 harness, twin+vote shortest 39.2): net tie-break beats shortest by >= +1.0 (CI above 0); leak test: score with the target's own label deleted must stay within 1.0 of the normal score.
Verdict "interleaving makes the product tests positive" = F2 and F3 and T1 and (T2 or T3 or T4). Otherwise NO. No "partly".
