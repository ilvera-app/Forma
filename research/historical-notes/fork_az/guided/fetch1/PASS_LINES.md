# FETCH1 pass lines (written 2026-12-08 BEFORE any FETCH1 number; I have seen the SYS2/SELF2/INTG1/G2/K1/PROVE2 reports, not any fetched piece)

Question: does fetching knowledge STEERED by the missing-knowledge list beat random fetching of the same size, WITHOUT leaking the test?

## Fixed protocol
- Steering input = ONLY the experience wishes: pieces of memory whose library is not a T1/T2/T3 library (system2 memory.add_experience_lazy rule). Wish words = function-name words. Missing wish = no allowed piece (other family, minhash<0.4) is >=99% right on the test columns (known for experience wishes only). Example behaviours = the wish's 20 example answers (fingerprints) -> nearest allowed memory pieces -> their words/families. NEVER T1/T2/T3 targets, names, libraries (a script asserts no T1/T2/T3 library is read by the steering code).
- One POOL for all arms: npm packages not already in memory/seen list, not BAD-pattern (as g2), size <= 6 MB, plus npm keyword-search results for the wish words (search results added to the pool for ALL arms).
- Arms (budget: 3,000 new T1+ pieces each, distinct behaviour inside the arm; fewer only if I say so):
  S  steered: score = sum idf(w)*(D_name[w]+0.5*D_nbr[w]) over name tokens (weight 1), keywords+description tokens (0.5), +family and depends-on bonus; fixed formula in rank.py, fixed BEFORE fetching.
  R  random draw from the same pool.
  P  popularity: npm downloads last month, highest first, same pool.
  N  steered by name only: idf-weighted D_name over the package-NAME tokens only.
- Ingest: g2 farm code (copied): no install scripts, tarballs, node --permission no writes/child processes, downloads deleted, disk C > 20 GB, <= 8 GB downloaded total. Check: PROVE2 T1 (R,O,Z,E + fresh) + widened class key (fresh-answer signature) ; failures quarantined (not counted).
- Evaluation: frozen T1(240)/T2(240)/T3(400), strict removal (library, relatives, deps, repo, author, near copy >0.5) applied to the NEW pieces; memory = old 12,395 + arm pieces; picker twin+vote; 3 draws of the picker rng; paired bootstrap over libraries (2,000).
- Leak test: re-score with, for every target, the NEW pieces whose function-name words equal the target's name words deleted (target's own label deleted). Also steering provenance assert.

## Pass lines
F1 (main): S minus R >= +2.0 points rebuilt on T1 or on T2, 95% interval lower bound > 0. 
F2 leak clean: (S minus R) after deleting same-name new pieces is >= (S minus R) before minus 1.5 points on the set that passes F1 (i.e. the gain is not same-name copies), and steering assert passes.
F3 steering beats name-only: S minus N >= +1.0 with interval > 0 (otherwise "keywords/behaviour add nothing over names").
F4 honest I-know coverage (share of wishes with a strong twin = a piece fitting all 20 examples AND >=99% on test columns... defined in evalf.py before running): S minus R >= +2.0, interval > 0.
F5 cost: report downloaded MB, CPU-hours and pieces per arm; cost per useful piece = downloaded MB / (rebuilt-target gain over old memory). No pass/fail.
F6 experience-wish coverage curve (missing wishes that get a correct piece vs new pieces added): reported per arm, no pass/fail.
Verdict rule: F1 and F2 both pass -> "steering helps". F1 fails -> "steering no better than random; more knowledge is log-linear, only the amount matters". Anything else is written as it is. No line moved after a number.

## Amendment 1 (written before any arm result; after a 120-package pilot)
Pilot (random pool names): 0.41 verified pieces per package and 0.32 MB per package. 3,000 pieces per arm x 4 arms would need ~30,000 packages = ~10 GB, more than the 8 GB cap. So: BUDGET = 2,000 T1+ pieces per arm (still <= 3,000), and if the 8 GB cap or time stops the farm earlier, ALL arms are cut to the same size (the smallest arm) before scoring. Strong-twin coverage (F4) = share of targets that have an allowed piece passing the REBUILT rule (>=99% all test columns, >=95% informative) in the arm's memory (oracle); I also report "know and right" = best piece fits all 20 examples AND is right. Missing wishes are computed against NON-TEST memory only (pieces of T1/T2/T3 libraries and their stems are never read by steering).

## Amendment 2 (before arm results)
Per-arm cap: an arm stops after 6,000 packages claimed from its own ranking (a low-yield arm must not eat the whole 8 GB cap); arms are cut to the same size before scoring. Metadata (description/keywords/deps/size) was fetched only for the top-12,000 by name score plus the first 19.7k pool names (npm 429 rate limit stopped a full fetch); packages without metadata are scored by name only in S (documented bias, it can only weaken S). Popularity = npm downloads last month; scoped packages have no count (0). Downloads for popularity come from api.npmjs.org.

## Amendment 3 (before any arm result; after 11 chunks)
(My first draft of this amendment mis-stated the yields; corrected here.) After 11 chunks (about 700 packages per arm) pieces per package were S 0.65, N 0.45, R 0.31, P 0.21 and falling. Time is the limit (about 100 packages per minute). Caps on claimed packages: S 6,000, N 6,000, R 8,000, P 8,000 (farm resumable, an arm stops at 2,000 pieces). Scoring: (a) EQUAL PIECES = every arm cut to the smallest arm's piece count (main, as in the question) and a curve of each arm at 250, 500, ... pieces; (b) EQUAL PACKAGES = first N claimed packages per arm (same download size) at a common N. Pass lines F1-F4 are judged on (a). (b) and the cost table are reported next to it, with no pass line.

## Amendment 4 (before any arm result)
Time rule: the farm is stopped (STOP file) when R and P have claimed 5,000 packages each, or at 17:30 clock time, whichever is first (in-flight chunks finish). Arms that are short are cut to the common size as in Amendment 3.

## Amendment 5 (before any arm result; arms still being fetched)
S has reached 2,000 pieces, R/N/P are lower. More power for the main questions: F1, F2, F4 (S vs R) are judged at n_SR = min(|S|,|R|) pieces (both arms cut to the first n_SR pieces in their own order); F3 (S vs N) at n_SN = min(|S|,|N|). Comparisons that include P use the all-arm common size. Tables for the all-arm common size and for equal packages are reported too.
