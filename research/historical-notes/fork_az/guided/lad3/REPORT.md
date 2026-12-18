# LAD3 report (finished by main session from the agent's runs; agent handed back early)

Pre-registered PASS (PASS_LINES.md 15:10): in >= 4 of 5 orders the best new arm solves >= 12/18, no base task slower than max(2x NOLIB, 5 s), 0 wrong in C.

| order | LIB-PICK (lad2) | PSC (pass 1) | PSC+REVISIT |
|---|---|---|---|
| main | 14/18 | 14/18 | 14/18 |
| s1 | 8/18 (max failed) | 12/18 | 14/18 |
| s2 | 3/12 (base tasks slower) | 5/18 | 13/18 |
| s3 | - | 9/18 | 14/18 |
| s4 | - | 10/18 | 13/18 |
| orders passed | - | 2/5 | **5/5** |

- PSC+REVISIT: **PASS** (5 of 5 orders, 13-14/18; base tasks never slower; 0 leaks).
- C check: 68 laws x 70,082 inputs, **0 wrong**.
- NOLIB solves 4/18 (main order).
- Caveats:
  - The pick filter is lad2's HAND filter (tuned to this ladder). The grammar size-3 filter misses many parts (PSCG final: 7/18 in the main order, 0 wrong; hand filter 14/18).
  - REVISIT spends extra time (up to 60 s per retried task); the "no base slower" check covers base tasks only.
  - REVISIT runs after the full pass, not after each new solve (declared in PASS_LINES).
  - NOLIB timing is from the main order only.
- Files: res/summary3.txt (full tables), res/C_PSC*.json, res/PSC*.log.
