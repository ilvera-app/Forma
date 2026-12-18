# SORT1 pass lines (written 21:3x on 2026-12-10, BEFORE any run)

Facts used for comparison (checked 21:30 from github.com/google-deepmind/alphadev README; Nature page was behind login):
AlphaDev fixed sorts: sort3 = 17, sort4 = 28, sort5 = 43 instructions, counting the loads and stores.
Known optimal sorting-network sizes (comparators): n=3:3, 4:5, 5:9, 6:12, 7:16, 8:19. Depths: 2,3,5,5,6,6.

Machine: x86-like. Registers, MOV, CMP, CMOVG/CMOVL/CMOVGE/CMOVLE, forward jumps JG/JLE. Loads and stores counted as 2n (one per element), like AlphaDev.
Exact check: every accepted program is run on ALL weak orderings of n values (all orders with ties: 13, 75, 541, 4683, 47293, 545835 inputs for n=3..8).
This is exact for programs that only compare and move values (all our instructions do).

(a) 0 wrong: every accepted program passes the full exact check. A second independent check (C/asm version on the real CPU, all weak orderings) must also give 0 wrong for every reported best program. PASS only if 0.
(b) Level A: best length <= 0.8 x baseline insertion-sort length for every n=3..8 (clear factor), AND real-CPU time of best <= 0.8 x baseline time for n>=4. Compare honestly with AlphaDev (3:17,4:28,5:43) and with 4 x optimal comparators + 2n (the plain cmov-network bound: 18,28,44,60,78,92). No pass/fail on beating AlphaDev; reported as is.
(c) Intuition beats random at equal tries: >= 5 seeds per n for n=3..5 (and 6..8 in transfer). PASS if the median best cost of intuition is lower than random at the same tries on at least 2 of 3 sizes, and the mean area under the cost curve is lower for intuition on all sizes, with the seed spread reported. 
(d) Transfer: tries needed to reach a fixed target cost (target = best cost reached by the random arm's median run at full budget) on n=6,7,8: carried-over intuition needs fewer tries (median) than fresh intuition on at least 2 of 3 sizes. "Compounding" (each new size cheaper than the last relative to fresh) reported, not required.
(e) Level B (if reached): report speedup over plain insertion sort in C and ratio vs qsort and std::sort at 16, 1k, 64k, 1M. Correctness 0 wrong vs reference on all tested arrays required.
