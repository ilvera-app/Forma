# STR1 pass lines (written 2026-12-08 BEFORE any STR1 number)
Question: does a STRING/LIST algorithm landscape + trace-first training fix the real-code gap that the boolean landscape (learn1) did not?
All gaps: paired bootstrap 95% over test items (real: over concept groups / families). Test data never trained on. One seed unless said; 3 seeds on the real guesser.
## Exact world (S-world: string/list language, JS semantics, domain checked on the whole domain by 2 evaluators)
S1 held-out behaviours (never in train), larger programs: trace-first net MRR beats root-only net by >= +0.05 (CI above 0), and beats shuffled labels and shallow twins by >= +0.05.
S2 K=1/3/10/30 variants per behaviour: report; "more variants helps" = K=10 minus K=1 above 0 with CI.
S3 audit: every stored program re-checked on the whole domain by BOTH evaluators; wrong count must be 0.
S4 the trace head predicts the inner values of held-out programs: feature accuracy above majority-class by >= +0.10.
## Real transfer (all four must be reported; a transfer claim needs R1 AND (R2 or R3))
R1 183 same-meaning questions: net vector (code-only) beats words .329 (CI above 0) AND beats untrained net, shuffled-landscape net (CI above 0). Fusion with raw behaviour (.346): raw+net - raw >= +0.02 CI above 0 and above fusion with shuffled/untrained.
R2 real guesser (throws + identity on unseen real functions, unseen probes): landscape-pretrained + exec beats exec-only by >= +0.01 on both heads, CI above 0, in >= 2 of 3 seeds, and beats shuffled-landscape pretrain.
R3 picker among tied pieces (grow1 T1/T2 harness, twin+vote 39.2 / 10.3, 240 strict targets): tie-break by net beats shortest by >= +1.0 CI above 0, no more false-friend losses than twin+vote.
R4 real traces: on real functions that the language can express (translated + verified equal to the real function on the whole domain), the net's trace feature accuracy on inner nodes beats majority by >= +0.10; AND net trained on landscape beats shuffled/untrained.
Verdict: "fixes the real gap" = R1 and (R2 or R3) pass. Otherwise it does not. No "partly".
