time: 2026-12-11T15:22:03.656Z
source: agent-a37687b1557c13d36.jsonl
(helper output, saved verbatim; not owner text)

# REAL1 report (2026-12-11, 16:09 to about 16:30)

The tool refused to write REPORT.md, so this message is the full report. Please save it as `fork_az/guided/real1/REPORT.md`.

- I wrote the plan and fixed the sample sizes first, in `guided/real1/PASS_LINES.md`.
- Third-party code ran only under `node --permission`: read-only files, no child processes, cleared env, network modules blocked. That covers the packages, the g2 units and the acorn parser. Jobs ran at BelowNormal with at most 3 node processes.
- The first acorn run used the normal environment. I re-ran it with a cleared environment, and the numbers below come from that second run.
- Nothing was improved; I only measured.
- I added two lines to MASTER.md. Nothing of mine is still running.

## Data
- **C, a new census.** I picked 200 random packages (seed 11) from the 2,000 named packages already installed in `AI/night2/a/pool`.
  - 169 of them loaded.
  - They have 2,339 exported functions. I tested 955 (at most 30 per package), with no filter.
- **S, the old string corpus.** This is pred1/data.pkl: 10,109 functions that take one text input, with real outputs on 480 inputs.
  - For 5,407 of them, proj2 had stored real outputs on 2,486 inputs (the 480, plus fresh and edge-case inputs).
  - S is biased. It was already filtered to "runs alone on one string", and exact twins were removed inside each batch of about 80 packages (29,692 exports became 21,863). So I did not use S for question 1.

## Q1: how many real functions can run (C, 955 functions)
I ran each function two ways. M1 loads the function's own package and calls it. M2 takes only the function's source text and runs it alone, like SLACC.

| | M1: with its package loaded | M2: source text alone |
|---|---|---|
| returns on at least 1 of 80 inputs | **76.4%** (79.5% if each package counts once) | **27.9%** (31.7% if each package counts once) |
| strict: returns on at least 25% of its type-guided inputs | 65.0% | 21.7% |
| gives 2 or more different answers | **44.8%** | **14.1%** |

Why the others fail:

| reason | M1 | M2 |
|---|---|---|
| uses a helper, constant or variable defined outside its own text | – | **537 (56%)** |
| throws on every input I gave | 158 (17%) | 45 |
| is a class (needs `new`) | 51 (5%) | 51 |
| uses an imported module (`_lodash`, `assert_1`) | – | 35 (4%) |
| returns a Promise (async) | 10 | 10 |
| native or bound function | – | 8 |
| browser globals / node globals / timeout | 2 / 0 / 3 | 2 / 1 / 0 |

- **Packages that did not load:** 31 of 200.
  - 11 need network or system modules, which the sandbox blocks.
  - About 14 need a package that is not installed (react, angular, zod, tailwind).
  - 6 have packaging problems.
- **Size matters.** M1 runs 89% of functions under 200 characters, but only 28% of those over 5,000.
- **"Runs" is generous.** 302 of the 730 functions that ran in M1 gave the same single answer on every input. In 8 of these that I read, the input check stopped the call before the real work began. So "reaches the real logic" is closer to the 2-answers line: 45% with the package, 14% alone.
- **In plain words:** with its package loaded, about 3 in 4 real functions run, close to SLACC's 78% for Java. Cut out alone, only about 1 in 4 runs. I/O and browser/node globals cause under 1% of failures. The main blocker is helpers and constants defined next to the function.

## Q2: same outputs, same behaviour?

| set | functions | groups with identical outputs | groups with 2+ members | functions in those groups |
|---|---|---|---|---|
| C, 64 mixed inputs | 428 that give 2+ answers | 364 | 31 (only 9 span 2+ packages with different code) | 95 (22%) |
| S, 480 text inputs | 10,109 | 9,512 | 346 | 943 (9%) |
| S subset, 2,486 inputs | 5,407 | **5,392 (99.7% distinct)** | only 16 matching pairs left | |

- **Hand check of 20 groups (10 from C, 10 from S, seed 5, labelled by me alone):**
  - **1 of 20** behave exactly the same: d3 `merge` and typebox `SetUnionMany`.
  - 6 of 20 do the same job but differ on edge cases: the dedent family, argmin, int32 to bytes, object to query string, string reverse.
  - 13 of 20 are different. Examples: `isBelow` vs `isAtMost`, hex upper vs lower, `isUint8` vs `isUint16`, `isOggFlac` vs `isOpus`, groups that throw on every input, and groups that return plain text unchanged.
  - **P1 (at least 16 of 20 truly the same): FAIL.**
- **More inputs break the groups.** 155 S groups have 2+ different sources and match on all 480 inputs. 148 of them split on the 2,486 inputs.
  - In the split groups, the functions usually differ on very few inputs: median 5 of 2,486. No group differs on more than 500.
  - Of the 7 groups that survive, 5 do the same job: singularize, stripHtml, extractEmails, extractUrls, strip trailing slash.
  - The other 2 differ: `collapse` vs `stripAcademicTitles`, and two `isAbsolute` where only one accepts `C:/`.
- **Inputs built from each function's own text literals split few groups:** 24 of 100 S groups and 6 of 25 C groups. Random plus edge-case inputs split far more.
- **In plain words:** functions that behave exactly alike across packages are almost absent. What repeats is the job (dedent, reverse, extract emails), and each copy handles edge cases its own way. A concept library would need to store "the job + its edge variants", not one exact behaviour.

## Q3: how skewed is concept frequency?
- **Behaviour groups are nearly flat, not Zipf.** In S, 91% of groups have one member at 480 inputs, and 99.7% of functions are distinct at 2,486. The biggest 1% of groups cover only 4.4% of functions (C: 6.5%), and the biggest 10% cover 15% (C: 23%). The largest groups are junk: same answer on every input, or a throw on every input.
- **Small code idioms are Zipf-like.** An idiom here is a syntax-tree node plus the kinds of its children, with method names kept and names and literals removed.

| | S (9,952 parsed) | C (921 parsed) |
|---|---|---|
| idiom uses / distinct idioms | 281,594 / 17,812 | 38,445 / 5,902 |
| share of uses covered by the top 10 | 21% | 20% |
| top 100 | 51% | 47% |
| top 1,000 | 84% | 80% |
| functions that use ONLY top-100 idioms | 8% | 4% |
| functions that use ONLY top-1,000 idioms | 31% | 23% |
| log-log slope | -1.36 | -1.09 |

- **New idioms keep appearing.** There were 448 distinct idioms after 100 functions, 3,880 after 1,000, and 17,812 after 9,952. That grows like n^0.66, with no plateau. 84% of the census idiom uses are of kinds already seen in S.
- **In plain words:** a small core of building blocks covers most uses. But most whole functions still contain at least one rare piece, and whole behaviours almost never repeat exactly.

## Q4: how many probe inputs until the groups stop changing?

| random probes | C: groups vs all 64 | S: groups vs all 480 | S (5,407 functions): groups vs all 2,486 | S: false merges vs 2,486 (pairs) |
|---|---|---|---|---|
| 16 | 91% | 69% | 72% | 61,127 |
| 32 | 97% | 80% | 83% | 15,618 |
| 64 | 100% | 88% | 89% | 7,859 |
| 128 | | 93% | 93% | 3,477 |
| 480 | | 100% | 97.3% | 586 |
| 1,000 | | | 98.4% | 189 |
| 2,000 | | | 99.9% | 8 |

- Share of S functions in a wrongly mixed group (compared with 480 inputs): 40% with 16 probes, 20% with 64, 6% with 240.
- **Chosen probes are much cheaper than random ones.** 19 chosen probes give 99% of the C groups that all 64 give. 97 chosen probes give 99% of the S groups that all 480 give.
- **In plain words:** for real text functions, 480 random inputs are not enough. The groups keep splitting until about 2,000 inputs (random plus edge cases). The splits come from rare edge inputs, so a few good edge probes beat many random ones.

## Honest limits
- I labelled the 20 groups alone, and "same job" is a judgement.
- C used 64 generic mixed-type inputs, plus 16 per function guessed from parameter names and how they are used. Better input guessing would raise the M1 and M2 numbers.
- M2 is stricter than SLACC: SLACC gives each Java fragment its class around it, while here the function gets nothing outside its own text.
- Failure reasons come from the main error message, which is a rough rule. I/O shows up only when it causes an error, and file reads inside the pool were allowed.
- C takes at most 30 functions per package. The pool is a popularity-ranked npm sample and is mostly utility packages.
- S is biased: pre-filtered, with exact twins removed inside each batch, which lowers its twin counts. C has no such filter and still shows few twins.

## Files (all in `C:\Users\ilver\Desktop\AI\fork_az\guided\real1\`)
- **Plan:** PASS_LINES.md
- **Scripts:** census.js and drive.py (Q1 census), c_ana.py, s_ana.py, s_more.py, s_ext.py, s_ext2.py, probe2.js and probe2.py (literal-mined probes), idioms.js
- **Results in `out\`:**
  - per-function census data: census.jsonl (plus census_first.jsonl and census_retry.jsonl)
  - c_ana.json, s_ana.json, s_more.json, s_ext.json, s_ext2.json, probe2.json, probe2_S.json, probe2_C.json, idioms_stats.json
  - the hand-check sources: c_handcheck.txt, s_handcheck.txt
