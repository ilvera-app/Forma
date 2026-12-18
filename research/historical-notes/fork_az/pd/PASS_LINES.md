# PD pass lines (Path D, near-twin critic). Written 2026-12-06 BEFORE any pd result number.
Seen before writing: t3/t4/t5 reports, bool10.bin file format, night5 report (146 usable pairs, baseline "fix is longer" 82%).
All designs are PROPOSALS until a line is met. Controls are named per line.

## Part 1: exact boolean world (all 331,590 functions of size <= 10, 6 variables, 64-row tables)
P1-a exactness: for 2,000 random near-twin pairs (P,Q): the stored difference set D (rows where they differ) re-checked
  by an independent python evaluation of both printed programs on all 64 rows: 0 wrong.
P1-b the plain-words description of D: D itself is a boolean function; its shortest program is looked up in the exact table
  (size <= 10). Line: for the pairs with Hamming distance <= 2 and a cheaper twin, >= 90% of D have a program of size <= 10
  (so the words exist). Not a pass if fewer.
P1-c near-twin exists: share of functions of min-size 8..10 that have a STRICTLY CHEAPER function within Hamming distance <= 2.
  Reported only (no line): it is a fact about the world, not a taste claim.
P1-d taste signal in this world (idea 12): "number of cheaper near-twins (d<=2)". No outside truth exists in the boolean world,
  so NO pass/fail is claimed for taste here. I only report it and compare with a shuffled control (random table of same size).
P1-e hand check: 20 pairs written in plain words and each verified by eye against the 64-row tables: 20 of 20 right.

## Part 2: real text functions (night2/a pool, t3 pool of 3,343 functions, 450 text probes)
P2-a close pairs: pairs of different package family whose 450-probe fingerprints differ on 1..5 probes (both >= 300 valid). Count only.
P2-b pair-aimed search: for same-fingerprint pairs from t3 (different family AND different source, >= 20 outputs) run a fixed edge
  battery (no look at the pair). Line: >= 50% of these "same" pairs get SPLIT by at least one battery input, 0 wrong (a split must
  re-run the same on a 2nd run: deterministic). Control: battery of the same size of plain random lowercase words: must split fewer.
P2-c hand check: 20 split pairs in plain words (what input, what each gives, which special case), I judge each: >= 16 of 20 are
  real special-case differences (not noise like locale-free randomness/time).

## Part 3: bug fix pairs (night4 verified pairs, 1,012). Same fixed probes + new edge battery. Split by repo (md5 mod 3 == 0 = test).
K1 early kill: usable pairs (>= 10 non-throw calls both sides, >= 3 distinct outputs, differ on >= 1 call) >= 150 AND repos >= 30.
  If K1 fails: say FAIL, results are exploratory only.
Baseline B0: longer source = fix (night5: 82%).
Signals computed ONLY on the difference set D (inputs where the two versions differ), one rule each, fixed before looking:
  S1 more distinct outputs on D = fix;  S2 throws on fewer D inputs = fix;  S3 fewer undefined/NaN/empty-string outputs on D = fix;
  S4 output equals input (returns it unchanged) on fewer D inputs = fix;  S5 |D| larger = fix (handles more cases).
J1: some single signal has test-repo accuracy >= 65% with lower 95% repo-bootstrap bound > 55%, AND beats the shuffled-label control's 97.5th percentile.
J2: that signal beats B0 by >= 3 points (paired repo bootstrap lower bound of difference > 0).
J3: a model (B0 length + all S1..S5, fit on train repos only) beats B0 alone on test repos by >= 3 points, lower bound > 0.
J4 hand check: 20 pairs in plain words (what special case did the fix add), I judge: report how many are real bug fixes.
Drop rule: if J1, J2, J3 all fail, the difference-set signal does not beat "longer".
