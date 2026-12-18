time: 2026-11-24T15:48:00.027Z
source: agent-ac7cb94e7bc5ca8d1.jsonl
(helper output, saved verbatim; not owner text)

Acknowledged: I will only change copies inside model/innov/ from now on. The env-guarded knobs I added to model/m16b/ts/srv.ts (E90CACHE, E90LOG, CALLN, RECN) stay, as you said; defaults are unchanged. A backup of the original is at model/innov/t/srv_e90_backup.ts.

I did not run a full 2 hours. I did E88-E91, one experiment each, then stopped to report. Each has a LOG.md line, and a SendMessage to main went out after each. All numbers below are checked.

New LOG lines (E88-E91 in model/innov/LOG.md):
- E88: Of E86's 26 "wrong" labels, 21 differ only on null/absent input rows, where the real function throws or defaults. 5 are truly wrong on normal inputs (escapeRegExp x2 missing the '.' escape, isSep constants 47/92, isCombiningMark range 768.., calculateCheckDigit constant 9). Probes built from the constants, strings and regex chars in the real function's source (3-90 per function, answered by the real function) catch 4 of those 5. They also expose 8 of the 28 "strict exact" labels as wrong (29%), and each flagged case was shown to be a real difference. Examples: escapeText is identity but the real function returns `\:` for ':'; trimTrailingBlankLines on "\n"; validateDisplayName on ";".
- E89: I reran the E84 base decoder on all 116 real lifted concepts. 52 came out "clean", and I certified each against its lifted real body with m13 certify. 37/52 are proven: 27 identical text, 1 by moves, 9 by the sound prover. 15 are unproved. An edge-grid check shows 3 of those 15 are really wrong (150 random inputs missed them) and 12 are right but lack moves. So 37 of the 49 truly right ones are proven (75.5%), only 10 of them non-trivially. No wrong answer got a proof. Missing moves: mul distributes over add (a*3 = a+a+a), not(le) <-> lt flip, eq('', a) <-> slen = 0, mul by 0.5 <-> div by 2.
- E90: In the stored long100 runs, 91% of wall time is the real checker server and the net is 0.5%. In 3 layer projects, 72% is pool generation: the expression enumerator 39%, the record/callee part 33%. A cache for duplicate pools saves only 3% (110 distinct of 113). Changing GEN_P (60 to 30) gives 0%. Callee cap 300 to 60 gives -10% with identical results (29/29 built and right, 0 wrong). Record cap 500 to 100 gives no speedup and loses 3 builds. Max size 4 to 3 gives -28% but loses 4 of 29 builds. No free halving was found. Proposal (untested): build size 3 first and size 4 only on failure. These layer projects are small (about 10 s each), so check the cap on long100 before trusting it.
- E91: Three-tier label on the same 52 answers, using the spec's own literals as probes, with no real oracle. Proven 37 (0 refuted). Refuted 2 (both really wrong). Tested-only 13 (12 right, 1 wrong). "Proven" was never wrong and "refuted" never right.

Top 3:
1. Random inputs and table rows both miss rare-branch inputs. Literals read from the real body are the cheap aimed questions. E86's "strict" set was 29% wrong, and E89's "clean" set was 5.8% wrong.
2. Proof is a stricter judge than 150 random inputs: it never accepted a wrong answer. Always report answers as proven, refuted or only tested. Cheap next step: add the 4 missing moves above.
3. Cost is the checker's pool enumeration, not the net. Safe cut: callee cap 60 (-10%). Bigger saving needs lazy or incremental pools (untested proposal).

Files, all under C:\Users\ilver\Desktop\AI\model\innov\: dec/e88a.py, e88b.py, e88lit.py, e89_eval.py, e89_pairs.py, e89_cert.ts, e89_edge.ts, e91.ts; t/e88_res.json, e89_*.json[l], t/e90/ (runs and logs). I only ran one or two python/node processes at a time with OMP/OPENBLAS/MKL threads set to 2.
