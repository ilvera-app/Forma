# T4 PASS LINES (written BEFORE any result). Rewrite laws: same thing, written differently.
World B = boolean, 6 vars, ops not/and/or/xor, consts F,T, size = number of nodes (as boolenum.c). World N = int8 number world (x, 0-3, neg, abs, add, sub, max, mul), 32 test inputs for grouping, exhaustive 256-value check for rules.
Mining: all trees (no dedupe) up to size 8 (B) / 6 (N), grouped by behaviour. Pairs inside a class -> rule candidates by (a) leaf abstraction, (b) maximal shared sub-term abstraction. Pattern variables stand for ANY function. Boolean ops are bit-wise, so a rule with k variables holds for all functions iff it holds on all 2^k bit assignments: that check is EXACT (not sampled). Number world: k<=3 vars checked on all 256^k values (exact); k>3 rules are dropped.
Rule set sizes: pairs per class capped (rep vs every tree + 30 random pairs); caps stated in report.

## Textbook list (from memory, fixed now; a=X0,b=X1,c=X2 are pattern variables)
B1 and-comm a&b=b&a | B2 or-comm | B3 xor-comm | B4 and-assoc a&(b&c)=(a&b)&c | B5 or-assoc | B6 xor-assoc
B7 a&(b|c)=(a&b)|(a&c) | B8 a|(b&c)=(a|b)&(a|c) | B9 a&(b^c)=(a&b)^(a&c)
B10 ~(a&b)=~a|~b | B11 ~(a|b)=~a&~b | B12 a&(a|b)=a | B13 a|(a&b)=a
B14 a&a=a | B15 a|a=a | B16 ~~a=a | B17 a^a=F | B18 a^F=a | B19 a^T=~a
B20 a&T=a | B21 a&F=F | B22 a|F=a | B23 a|T=T | B24 a&~a=F | B25 a|~a=T | B26 ~T=F | B27 ~F=T
B28 a^b=(a&~b)|(~a&b) | B29 a^b=(a|b)&~(a&b) | B30 ~(a^b)=a^~b | B31 ~a^~b=a^b
B32 a^(a&b)=a&~b | B33 a^(a|b)=b&~a | B34 a|b=(a^b)^(a&b) | B35 a&(a^b)=a&~b
B36 a|(~a&b)=a|b | B37 a&(~a|b)=a&b | B38 (a&b)|(a&~b)=a | B39 (a|b)&(a|~b)=a | B40 a^(a^b)=b
B41 a|b=~(~a&~b) | B42 a&b=~(~a|~b) | B43 ~a=a^T
B44 consensus (a&b)|(~a&c)|(b&c)=(a&b)|(~a&c) [size 12, out of mining range]
B45 a&(b|~b... skip]. (B45 not used.)
"In range" = both sides have pattern size <= 8 as a rule (size counts a variable as 1). B44 is out of range; others in range (B44 and B6/B9 etc are checked by the program, the range flag is computed by the program, not by hand).
Number world textbook (N list): N1 a+b=b+a, N2 a*b=b*a, N3 max(a,b)=max(b,a), N4 a+(b+c)=(a+b)+c, N5 a*(b*c)=(a*b)*c, N6 a*(b+c)=a*b+a*c, N7 neg(neg a)=a, N8 a-a=0, N9 a+0=a, N10 a*1=a, N11 a*0=0, N12 abs(abs a)=abs a, N13 max(a,a)=a, N14 abs(neg a)=abs a, N15 a-b=a+neg b, N16 neg(a+b)=neg a+neg b, N17 a+neg a=0, N18 a-0=a, N19 0-a=neg a, N20 a*neg b=neg(a*b), N21 max(a,b)+... skipped, N22 a*2=a+a, N23 a*3=(a+a)+a ... (only those that fit size range count).
"Rediscovered" = the law (either direction) is a substitution instance of a mined VERIFIED rule, or equal to one up to variable renaming. (Instance = pattern vars of mined rule matched to sub-terms of the law.)

## Pass lines
T1: >= 80% of in-range boolean textbook laws rediscovered (B list, program decides range). Also report the all-laws figure and the number world figure. PASS if boolean in-range >= 80%.
T2: discovers rules NOT in the textbook: after exact verification, remove rules that are an instance of a textbook law or that textbook rules derive (bounded search, 20000 states, from lhs to rhs with vars as constants, both directions). PASS if >= 5 distinct (after removing instances of each other) surviving rules, each hand-checked in 5+ concrete examples. If 0 survive: say so (then the textbook set is complete over this range = a good, honest answer, but T2 = FAIL).
T3: on 5,000 random programs (sizes 7-12, exact min size from the table to size 12), with the same search budget (1,500 expansions, size slack +2):
  fraction reaching true minimal size: discovered set D must beat textbook set T by >= 3 percentage points absolute AND beat a random rule subset R of the same size as D (drawn from all verified mined rules, 3 draws, mean) by >= 3 points. Mean excess (size - min) is also reported. PASS only if both hold. Controls: T, R, also T+D, and "no rules".
  Early kill signal: on the first 300 programs, if D is not better than T by >= 1 point: stop and write the failure.
T4: report: for >= 2000 same-behaviour pairs, classify (size diff, depth diff, shared sub-terms, step cost = distinct internal sub-terms evaluated with sharing). 10 examples in plain words, hand-checked by the program evaluating both sides on all 64 inputs. PASS = delivered with 0 wrong examples.
Rules are proposals. Failures are written as failures.
