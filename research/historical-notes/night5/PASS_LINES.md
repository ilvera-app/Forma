# N5 pass lines (written 2026-12-06 BEFORE any probe output of any bug pair was looked at by me)
Seen before writing: N3-D and N4 reports; N4 pair counts (1,012 pairs both sides VERIFIED; 680 strict). No behaviour number of parent vs fix.
All of this is a PROPOSAL until a line below is met.

## Data
Pairs = night4 bug pairs where parent (b) and fix (a) both status ok and VERIFIED (ndiff 0 vs original). Same 1,262 fixed probe calls (night4/doms.json).
Run both extracted units, sandboxed (node --permission, no write, no child process, cleared env, network blocked), 1 process at a time, Idle priority.
USABLE pair = both versions: >= 10 calls that do not throw, >= 3 different outputs; AND the two versions differ on >= 1 probe call.
Count per repo. Repo clusters: report repos behind usable pairs.
Split by repo: test repos = md5(repo name) mod 3 == 0, train = the rest. Anything chosen (feature set, weights, thresholds) uses train repos only. Test repos are scored once.

## K1 (early kill, before any judge number): usable pairs >= 150 AND repos >= 30.
Under it: report FAIL, run nothing else except the counts.
## K2 (crowd pull): pairs with >= 1 twin (see below) and >= 5 differing calls where a twin is informative must be >= 100, else "not tested".

## Test 1: test-free judge
Task: unordered pair (X,Y) in random order (fixed seed), say which is the fix. No test, no LLM.
Baseline B0 = "longer source (characters) is the fix". Also report coin (50%).
Signals (one rule each, direction fixed in advance, ties = no answer, accuracy on answered, plus coverage):
 S_len longer = fix. S_throw fewer calls that throw = fix. S_undef fewer undefined/NaN outputs = fix.
 S_idem higher idempotence rate (output fed back in, same type as input, equal output) = fix.
 S_rich more distinct outputs = fix. S_crowd version whose outputs on the differing calls agree more with twin consensus = fix (only pairs with twins).
 S_cross: which version agrees MORE with all pool functions of other repos on the calls (informative-output matches counted) = fix.
 Model M = logistic regression on the signed differences of the above features WITHOUT length, trained on train repos, one fit, test once.
 Model M+L = same with length added.
Pass lines (test repos, 95% bootstrap interval over REPOS, 2,000 resamples):
 J1: M (no length) accuracy >= 65% with lower bound > 55%.
 J2: M beats B0 on the same pairs: point estimate higher AND lower bound of the difference > 0.
 J3: M+L beats B0 with lower bound of the difference > 0 (does behaviour add to length?).
 J4: shuffled control: labels permuted across train pairs, same fit, tested on the true test labels, 200 times: real M accuracy must be above the 97.5th percentile of control.
 J5: hand check of >= 20 pairs where M and B0 disagree, read by hand: report how many M is truly right (a real fix is the one with the intended behaviour). No line, only reported.
If B0 on the usable pairs is under 60%, say so (then "beat the baseline" is weak).
If any single signal (not M) alone meets J1+J2 it is reported as the finding, but it was one of ~7 signals: a Bonferroni note is written (needs lower bound > 50% at 99.3% level).

## Test 2: crowd pull
Twin of a pair = a pool function (night2/a fp.jsonl, 8,536 functions) of a different package family than the pair's repo (name equal to repo or family: excluded) with, on the calls where parent and fix AGREE (not on the differing calls),
 informative-output agreement sim >= 0.90 in some input kind with >= 8 informative inputs there (N2-A rule: informative = no throw and < 10% of all functions give the same output; weights -log share).
 No twin is chosen using the differing calls.
Pull measure: on each differing call where a twin consensus exists (>= 1 twin informative, output of majority of twins), the fix "moves toward" if fix output == consensus and parent != consensus; "moves away" if parent == consensus and fix != consensus. Pair score = toward - away; pair answered if != 0.
 C1: among answered pairs (test repos, and also all repos) toward-share >= 60% with lower bound (95%, over repos) > 50%.
 C2: control: replace the twin consensus by a random pool function with the same input-kind coverage and informative on the same calls (200 draws): toward-share of the true twins must exceed the 97.5th percentile.
 C3: report number of pairs with any twin, number with twin and differing call, number of repos.
Not rounded. Anything under a line is FAIL.
