# DISC1 pass lines (written BEFORE any result)
Known optima are NOT given to the search (only used afterwards as the answer key).
S1 sorting networks n=3..8: search finds a verified network (all 2^n 0-1 inputs, 2nd implementation checks all n! permutations) of known optimal size 3,5,9,12,16,19.
   PASS = reaches optimum for every n in 3..8 at the stated compute. Anything else is reported per n.
S1c guided vs plain at EQUAL compute (same beam width, same expansions): PASS only if guided reaches optimum where plain does not, or with fewer expansions, over >=5 seeds. Else: "no gain".
S2 boolean circuits {AND,OR,XOR,NOT, NOT costs 1}: exact optimum by exhaustive search is the answer key for 4-input functions (as far as exhaustive reaches; unresolved ones are said so).
   PASS = heuristic search matches exhaustive size on >=99% of resolved functions; every circuit re-evaluated by a 2nd implementation.
S3 Strassen: search finds a verified exact rank-7 integer bilinear algorithm for 2x2 (polynomial identity checked exactly). PASS = found from scratch (no Strassen coefficients given). 3x3 below 27: any verified rank <27 = reported; 23 is a stretch.
S4 bit tricks: only if time remains; otherwise reported NOT DONE.
BETTER-THAN-KNOWN: counts as a discovery only with exact independent verification AND a second implementation. Expected: none.
