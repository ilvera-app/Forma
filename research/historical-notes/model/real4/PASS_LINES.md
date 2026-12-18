# PASS LINES for model/real4 (R4: MUCH MORE REAL DATA), written 2026-11-24 BEFORE the final runs
Data: the 10 old repos + 30-60 new public TS/JS libraries (shallow clones, read-only, hashes in tsmeasure/repos/VERSIONS.txt). Pipeline = R1 pass (r1/) then R2 pass (r2/) over all repos, same black-box rule: repo code is only RUN as single functions/classes, never installed, no install scripts.
V1  REPOS: at least +30 new repos cloned (target 30-60); hashes recorded for every one; disk rule kept (C: free >= 100 GB, project folder < 100 GB).
V2  KEPT: at least 5,000 kept concepts in total (function concept graphs + class concepts + method sub-concepts with a statement, R1+R2 together, old repos included).
V3  EVERY SKIP HAS A REASON: found = kept + skipped per repo and in total; skips grouped by reason; the table adds up. (Honest note: plain-CommonJS repos (require/module.exports) are expected to be skipped with a reason, not read.)
V4  REFUTED: on the second fresh set at most 1% of the statements that survive mining + first fresh check are refuted (reported, separately for fn / state); every kept table replays exactly (0 mismatches).
V5  SPLIT (a) BY FILE: hash(repo/file) mod 5 = 0 is held out (same rule as R1/R2); no file in both train and held-out.
V6  SPLIT (b) BY WHOLE REPO: a fixed list of repos is entirely held out (chosen by a seeded hash before looking at results, about 1 in 5 repos; spread over kinds); no repo in both sides.
V7  TWINS: for both splits report the share of held-out concepts that have an exact twin in train (twin = same kind, same input/output types, same set of statement signatures; also reported: same behaviour table). Report the number of held-out concepts with NO twin ("truly new"). Held-out sets are also given in a deduped form (no exact twin of train kept: "no-twin held-out").
V8  LOOK AT EXAMPLES: at least 10 random kept concepts from NEW repos (incl. 5 from held-out repos), 10 random statements and 10 random skips read by eye and described in plain words; one honest sentence about what the numbers hide.
V9  FORMAT: graph files validate (every statement kind known, concept ids unique, methods have a parent) as in GRAPH_FORMAT2.md.
A line is PASS only if met exactly; a miss is reported as FAIL.
