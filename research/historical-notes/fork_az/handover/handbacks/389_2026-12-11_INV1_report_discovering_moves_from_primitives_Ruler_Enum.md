time: 2026-12-11T11:04:16.704Z
source: agent-a4a3f3de0c259d348.jsonl
(helper output, saved verbatim; not owner text)

# INV1 report: discovering moves from primitives (Ruler/Enumo style) [PROPOSAL test]

Ran from 11:27 to 12:06, CPU only, BelowNormal priority, at most 3 of my processes at a time. I wrote PASS_LINES.md before any run. Writing REPORT.md was refused, so the full report is here. [POST-HOC] marks every change I made after seeing results. Folder: `C:\Users\ilver\Desktop\AI\fork_az\guided\inv1\`. No processes of mine are still running. Milestone lines are in fork_az/MASTER.md. My 12:05 MASTER line still says the report is in guided/inv1/REPORT.md, but that file does not exist; the 12:06 line after it corrects this.

## 1. Plain answer
- **Quicksort: PASS.** It was invented from generic parts, with no sort skeleton given.
  - Found on the task itself: about 1 s, 3 checked candidates.
  - It also carries over from descending sort (sortD) to the suite.
  - C check: 0 wrong. Growth 1.01–1.17.
- **Linear select (median): FAIL by the pipeline's own rule.**
  - The quickselect law was found from the parts in 13 s and passed the bounded check.
  - The first law the cost judge accepted uses pivot `a[p0//2+1]`, which is quadratic in C (growth 1.94).
  - The same search also finds linear versions (C growth 1.002 and 1.078). The Python cost judge, which tests only n = 32..128, cannot tell them apart.
  - [POST-HOC] A "pick the cheapest accepted law" rule would choose a linear one (C 1.078). I do not count this.
- **Log search: FAIL.** Only laws that step one item at a time were found (for example `a[p0]!=a[0] ? F(a,p0+1,p1) : F(a,0,1)`). They are correct but still linear, and the cost judge rejected them all.
- **Main pass line (at least 2 of 3 targets): FAIL.** 1 of 3 by the strict rule; 2 of 3 only with the post-hoc rule.
- **C check: 0 wrong** in all 8 accepted programs and in the 5 extra median laws (13 programs, about 70k inputs each; Python and C step counts agree).

## 2. What was built
- **disc.py — the grammar** (generic list and number parts):
  - lists: `a`, `[]`, `[v]`, `filter(x OP v, L)`, `head(L)`, `L ++ L`, `F(L, numbers)`, `if(test, L, L)`
  - items: `a[i]`
  - numbers: params, 0, 1, n, `len(L)`, `+`, `-`, `//2`, `+1`
  - tests: `i<j`, `v OP w`
- **Lifting a number to a parameter** is reused from sort4's psplit.
- **disc.py — term pools:** terms are built bottom-up. Terms that give the same outputs on 48 probe inputs are merged into one (the "fingerprint").
- **disc.py — the solver** tries three generic shapes:
  - a direct match;
  - a concat, by splitting off a known start of the target;
  - an if-chain that splits the cases (the EUSolver idea).
- **Checks, in order:**
  1. A bounded check over all length-5 lists with values 0..3, plus 600 random lists and edge cases (sorted, reversed, all equal, two values), for every parameter value.
  2. sort4's acceptance rule: cheaper, AND growth at least 0.3 lower, AND passes the exact verify set.
  3. The gcc C check (final.py, independent reference).
- **compile_law.py** turns a law into the sort4 language.
- **run.py** runs three modes: train on a behaviour, search the task itself, or apply stored moves. A carried-over move has its comparison ops turned into holes and refilled.
- **rules.py** finds task-free rules (Ruler style): X and Y are lists, v and w are values.

## 3. Task-free rules (phase A)
| step | count |
|---|---|
| terms (size ≤ 4) | 12,900 |
| distinct fingerprints | 851 |
| candidate rules | 12,049 |
| passed the exhaustive bounded check | 12,049 (0 wrong) |
| kept as the "minimal" set | 662 |

The minimal-set filter is weak: plain rewriting, with no v/w symmetry and no commutativity. Real Ruler would keep far fewer.

10 examples:
1. `filt(x>=v, filt(x<v, X)) ==> []`
2. `filt(x>v, filt(x<=v, X)) ==> []`
3. `filt(x<=v, filt(x>=v, filt(x==w, X))) ==> filt(x==v, filt(x==w, X))`
4. `filt(x<=w, filt(x<=v, head(X))) ==> filt(x<=v, filt(x<=w, head(X)))`
5. `filt(x==v, filt(x>w, filt(x<v, X))) ==> []`
6. `filt(x!=v, filt(x!=w, filt(x!=v, X))) ==> filt(x!=v, filt(x!=w, X))`
7. `filt(x<=v, head(filt(x==v, X))) ==> head(filt(x==v, X))`
8. `filt(x==v, filt(x!=w, [v])) ==> filt(x!=w, [v])`
9. `filt(x==w, [w] ++ [v]) ==> [w] ++ filt(x==v, [w])`
10. `filt(x!=v, []) ==> []`

These rules are true, but they did not drive the target finds; the fingerprint merge and the solver did.

## 4. Laws found (exact terms) and targets
| behaviour | how | law | sort4 judge | C wrong / growth |
|---|---|---|---|---|
| sort, sortA | carried over from sortD | `F({x in a \| x<a[n//2]}) ++ {x in a \| x==a[n//2]} ++ F({x in a \| x>a[n//2]})` | accepted (Python growth 1.43 vs 1.94) | 0 / 1.168 |
| sort_nearly | carried over from sortD | same | accepted | 0 / 1.122 |
| sort_small, sortA_small | carried over from sortD | same, pivot a[0] | accepted | 0 / 1.008 |
| sortD (training) | found on itself | `F({x>a[n//2]}) ++ {x==a[n//2]} ++ F({x<a[n//2]})` | accepted | 0 / 1.159 |
| median | found on itself | `(p0<len({x<a[p0//2+1]}) ? F({x<a[p0//2+1]}, p0) : (p0<len({x<=a[p0//2+1]}) ? [a[p0//2+1]] : F({x>a[p0//2+1]}, p0-len({x<=a[p0//2+1]}))))` | accepted (Python 0.97 vs 1.97) | 0 / **1.942 (quadratic)** |
| median, other laws from the same search (beam 12) | found on itself | pivots a[n//2+1], a[(1+n)//2+1], a[(1+n)//2], a[(p0+n)//2], a[(p0+1)//2+1] | all accepted | 0 / 1.078, 1.002, 1.242, 1.96, 1.773 |
| rankA_q1 (training) | found on itself | same shape, pivot a[p0] | accepted (Python 0.785) | 0 / 2.071 |
| median from the rankA_q1 move | carried over | passes the bounded check | rejected | - |
| search, existsD_eq | found on itself | only step-by-one laws | rejected | - |
| ksmall, dedup, dedup_small | carried over | no move fits | - | - |

## 5. Tries
| target | inv1, found on the task itself | inv1, carried over | sort4 hand moves (size order) | random over the same merged pool |
|---|---|---|---|---|
| quicksort | 3 checked candidates; 3,996 terms built; 1.1 s | move 4 of 6; 1,393 cheap probe tries | 65 | 0 hits in 20,000 samples |
| quickselect | 1 checked candidate (quadratic in C); 38,122 terms; 13 s | FAIL | 311 | 0 hits in 20,000 samples |
| log search | FAIL: 50 checked candidates; up to 544k terms | FAIL | 263 | - |

A "try" here is one checked candidate law; in sort4 it was one structure, with checks inside. The two counts are not the same unit.

## 6. Pass lines
| line | result |
|---|---|
| P1: ≥ 20 confirmed task-free rules, 10 examples | **PASS** (662 kept; minimality weak) |
| P2: ≥ 2 of 3 targets | **FAIL** (1 of 3) |
| P3: no move equals a hand skeleton; carry-over reported apart | **PASS by the letter**; see the audit for close parts |
| P4: 0 wrong in C | **PASS** (13 programs) |
| P5: tries ≤ sort4 and < random | **PASS for quicksort only**; search FAIL; median not valid |
| P6: raw sizes reported | **PASS** |

## 7. Cheat audit (your 4 points)
**(1) Exact terms, and are the solver shapes skeletons?**
- The exact terms are in section 4.
- `filter(x OP a[i], L)` is sort4's PART part, and `F(...)` is its REC part. They are generic, but I chose them knowing the targets.
- The concat-by-start and if-chain shapes are generic synthesis methods, not the quicksort or quickselect skeleton.
- Quickselect was assembled by the solver: the tests `p<len(part)`, the pieces `F(part, p-len(part))` and `[pivot]`, and their order. In sort4 this whole "select a child by p vs part sizes" was one given move.
- **Hand bias:** my number pool deliberately builds "parameter minus the length of a one-level filter", which puts `p-len(part)` in reach. This is generic arithmetic, but I chose the depth. It is a partial skeleton bias.
- No discovered term equals a sort4 move structure. Hand moves were dict structures such as split, range and table; discovered moves are terms.

**(2) Space size and candidates.**
- Terms built: sort 3,996; median 38,122; search up to 544k.
- Candidates that passed the probes and went to the bounded check: sort 3; median 1 (8 at beam 12); search 50, all wrong or linear.

**(3) What the fingerprint merge buys (sortA, same grammar).**

| | no merge | with merge |
|---|---|---|
| list terms | 74,495 | 1,844 |
| 3-part concat space | 4.1e14 | 6.3e9 |
| if-chain space | 1.4e22 | 1.8e14 |

- Random sampling found 0 hits in 20,000 tries, for both concat and if-chain shapes.
- The rankA_mid no-merge baseline was stopped unfinished.
- **A* was not run.**

**(4) The "shrink the work most" bias is [POST-HOC].**
- What it does: it prefers recursive calls whose input is a small share of the original.
- When added: after search failed.
- Is it generic? It is a generic improvement preference, but leaning toward divide-and-conquer.
- When I ranked it first, it broke quickselect, so I reverted to "most cases covered first, bias as tie-break".
- It did not find binary search.

**Other [POST-HOC] changes:**
1. F-calls may be undefined on some probes (needed for any if-split).
2. Fewer number arguments for F-calls (speed).
3. CEGIS: a rejected law adds its counterexample to the probes.
4. Edge-case inputs in the bounded check (your Ruler tip).
5. Keep going past laws that pass the check but fail the cost judge.
6. Beam 4 → 6.
7. Neutral rank for non-recursive pieces.
8. The beam-12 median list was made after seeing the C result; it is shown as information only.

**Oracle and carry-over:**
- Oracle = the correct slow program of the same behaviour, as in sort4. The bug-fix stage was not rerun: the buggy suite starts map to tasks4's correct slow programs. Acceptance uses the suite's own checker, domain and cost shapes.
- The sort carry-over from sortD is a mirror: the comparison ops are holes refilled from 6^3 options.
- rankA_q1 after lifting is the same function as median; only the pivot differs.

## 8. Verdict
- Inventing quicksort from primitives works: it is cheap, checked and carried over. This is the first time the quicksort shape was not handed in as a move.
- Quickselect is found as a correct law, but the cost judge only sees small inputs (n ≤ 128) and picks a quadratic pivot.
- Binary search is not found.
- The task-free rules are true but were not used for the targets.

## 9. Next steps [PROPOSAL]
1. Make the cost judge see growth, with n = 512 and 2048 runs in C. Keep all checked laws and pick the cheapest. Section 4 shows this would likely make median pass.
2. For search: score checked laws by how much work the recursive call keeps, as a filter after the check, not as a solver rank. Add probes with long runs of equal values.
3. Real Ruler minimality (equality saturation with an e-graph, v/w symmetry). Then test whether the rules shrink the pools.
4. Run an A* / plain exhaustive baseline (the CGO 2025 bar). Not done here.

## Files (in `C:\Users\ilver\Desktop\AI\fork_az\guided\inv1\`)
- PASS_LINES.md
- New code: disc.py, compile_law.py, run.py, rules.py, applyall.py, ccheck.py, allmed.py, nodedup.py, t_disc.py, t_comp.py, prof.py
- Copies of the sort4 code, unchanged.
- `res\`:
  - rules.json
  - self_*.json/.log, train_*.json/.log
  - apply_A.json, applyA.log
  - ccheck.json/.log
  - allmed.json
  - nodedup.json/.log
