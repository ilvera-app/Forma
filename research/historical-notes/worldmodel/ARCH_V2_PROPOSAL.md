# ARCH V2 (PROPOSAL, untested) - 2026-12-05

Owner's flow: owner + Claude brainstorm and agree a plan -> Claude hands the plan to OUR engine -> the engine knows the repo (where everything is, naming, architecture), makes the change fast, checks it, reports back.
Claude = world knowledge + planning. Our engine = fast, exact doer. Built mostly from existing open-source parts, stitched together.

| # | component | job | reuse (exists) | ours (already built) |
|---|---|---|---|---|
| 1 | Planner | brainstorm, plan, world knowledge | Claude | - |
| 2 | Hand-off | Claude calls the engine as a tool | MCP (Model Context Protocol) | - |
| 3 | Repo map | knows every file, symbol, caller, type | tree-sitter, TypeScript compiler API / LSP, SCIP index | e2e concept graph (mind.py) |
| 4 | Change language | exact edits instead of writing text: rename, move, add param, extract, add file from pattern | ts-morph, jscodeshift, ast-grep, Comby, OpenRewrite (Java) | rs1 e-graph moves |
| 5 | House style | naming, folder layout, patterns of THIS repo | mined from the repo + git history | - |
| 6 | Checker | type check, tests, behaviour same, proof | tsc / rustc, test runners, fast-check | cp1 record/replay, pv4 prover, sq1 sequences |
| 7 | Translator | migrate to another language | - | t2/t4 JS -> Rust |
| 8 | Memory | decisions and why | decision files in repo, git log | worldmodel logs |

Speed comes from exact edit tools (milliseconds) instead of writing code token by token.
Learned parts (small, later): rank where a change goes, pick names in house style, pick which edit tool. Train on the repo's own history + bd2/bd3 real bugs.

First slice (proposal): one MCP server over one real TS repo with repo map + 3 edits (rename, add parameter everywhere, move function) + type check + tests + replay. Measure: time and correctness vs Claude editing by hand.
