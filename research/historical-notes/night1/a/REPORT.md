# night1/a: wild ideas about how MEANING is stored (2026-12-06)

All ideas are PROPOSALS. Two were tested on real code. Pass lines: PASS_LINES.md (written before any probe output).

## Short answer
- Test 1: a function stored only as BEHAVIOUR finds its independent twin in other libraries far better than its text does.
  But my new twist (throw away the outputs too) was NOT better than just comparing outputs. 3 of 4 lines pass, so the full idea is NOT supported.
- Test 2: "bugs are scratches on a symmetry" points at real bugs better than random, but NOT better than a very dumb rule. 1 of 2 lines. Not a breakthrough.
- Neither is a breakthrough. Neither writes any code.

## The ideas

### 1. Distinction mind (TESTED, T1)
A function is only the list of "which situations it treats the same, which it tells apart". No syntax, no names, no output format.
Building = combining distinctions until they match the wish.
Why it may be impossible: if every input gives a different output (parsers), nothing is left. Exact values must come back somehow.
Exists? Close relatives: finding same-behaviour code by random testing, embeddings from execution traces (TREX).
Input-splitting as the whole code representation: my short search found none. That does not prove it is new.

### 2. Scratch on a symmetry (TESTED, T2)
Poke the input (space, upper case, doubled...). Laws that hold almost always are the code's "shape". The few places that break them are suspects.
Why it may be impossible: many real bugs break no law; many correct special cases do.
Exists? Largely yes: likely-invariant violation tools (Daikon, DIDUCE, from memory) and metamorphic relation mining (MR-Scout, GenMorph).

### 3. Influence weather
Code is a field: which input piece pushes which output piece. The AI sharpens this field from blurry to sharp, operations are filled in last.
Why it may be impossible: knowing who influences whom does not say what is computed. Hidden influence through branches.
Exists? Parts: taint tracking, data provenance, program dependence graphs. As the thing an AI generates: not found (not searched deeply).

### 4. History sculpting
Start with ALL possible event histories. Each wish cuts some away, like carving stone. The program is what is left. Nothing is "written".
Why it may be impossible: the number of histories explodes; hard to see if what is left can be run.
Exists? Yes in part: reactive synthesis, Harel's Behavioral Programming (from memory).

### 5. Meaning as physics
Wishes are springs, the program is the resting shape of a continuous material. Thinking = relaxing.
Why it may be impossible: code is jumpy; tiny change, totally different behaviour. Relaxation gets stuck.
Exists? Yes in part: differentiable program synthesis, energy-based models (from memory). Diffusion on syntax trees exists (Kapur et al 2024).

### 6. Fix by bending the world, not the code
A bug fix = a region of inputs plus "treat these like those". No code edit at all.
Why it may be impossible: many fixes need new output that old code can never give.
Exists? Yes: data diversity (Ammann and Knight), input rectification (Long and Rinard).

### 7. Dream the run, then fold it
Diffusion makes example RUNS (cause and effect chains), blurry to sharp; loops and rules appear by folding repeated pieces.
Why it may be impossible: runs for different inputs must agree on one rule; folding can fit anything.
Exists? Old: synthesis from traces (Biermann, from memory). Trace diffusion exists for kernel traces (TraceSynth 2026), not to make programs.

### 8. Shape of the edges
Store only WHERE behaviour changes (the borders in input space) and what is on each side. Code = a map of countries.
Why it may be impossible: inputs like text have no simple geometry; borders can be endless.
Exists? Related: symbolic execution path conditions, input-space partition testing.

## Test 1: distinction mind
Data: 955 npm packages installed in night1/a/pool; 373 gave usable functions: 1,075 functions, run on 1,263 fixed strings.
Questions: 79 functions in 20 hand-named concept groups (escape HTML, camel case, dirname, glob check...). Task: find a same-concept
function from ANOTHER library among about 1,000. Copies by text (>80%) and lodash twins removed.

| way of storing a function | found in top 5 | top 1 | mean 1/rank |
|---|---|---|---|
| D: only distinctions (the idea) | 72% | 28% | 0.50 |
| O: raw outputs | 84% | 27% | 0.54 |
| T: output types | 28% | 6% | 0.16 |
| S: source text overlap | 22% | 5% | 0.13 |
| SHUF: shuffled distinctions (control) | 3% | 0% | 0.02 |

| line | result |
|---|---|
| P1 D top-5 >= 50% | PASS (72%) |
| P2 D > shuffled | PASS (+0.48, 95% 0.35..0.63) |
| P3 D > text | PASS (+0.37, 0.22..0.53) |
| P4 D > raw outputs | FAIL (-0.05, -0.18..+0.10) |

Looked at the cases (t1_detail.txt):
- Behaviour finds twins text cannot: lodash kebabCase -> change-case kebabCase rank 1 by behaviour, rank 600+ by text.
- D fails completely on query-string parsers (rank about 340-400; raw outputs: rank 1-2). Reason: nearly every input gives a different output.
- D wins where outputs fail: strip-comments (1 vs 55), url-parse (1 vs 536; but other URL parsers stay bad for both).
- Extra check after seeing results (not a pass line): also counting same-author libraries as one: nearly the same numbers, text still far behind.

Limits: text baseline is simple word overlap, NOT a neural code embedding. Only one-string-input functions. I chose the groups and probe strings
(the strings cover html, paths, urls etc, so they suit these groups). Finding by behaviour itself is known; this is not new science.
Deviation from PASS_LINES: the pool was to be existing node_modules; j1's folders were being deleted during my run, so I installed my own pool
(npm, install scripts off).

## Test 2: scratch on a symmetry, real bugs
Data: 1,188 clean real bugs (bd2+bd3). Code run on generic strings plus strings from the buggy file.
Most gave no visible difference on these strings or could not take one string. Left: 97 functions, 69 bugs.
Only 55 of the 97 had any near-law.

| way of picking 10 suspect inputs | share that really hit the bug |
|---|---|
| random | 3.2% |
| near-laws (the idea) | 6.6% |
| dumb rule: rarest kind of output | 6.6% |

| line | result |
|---|---|
| Q1 better than random | PASS (+3.3 points, 95% 1.2..5.7) |
| Q2 better than dumb rule | FAIL (0.0, -4.1..+3.4) |

Looked at cases: nice hits exist (postcss-value-parser stray ")" 9 of 10; strnum zeros 6 of 10) but only 3 functions had 3 or more of 10 on the bug.
32 of the 55 with a law hit nothing. Verdict: not worth building as it is. No bug is found by itself: a person still has to say which suspect is wrong.

## What I would try next (PROPOSALS, untested)
1. Store a function as distinctions AND outputs together; they failed on different cases. Must be a new test with new groups, not these.
2. Use behaviour twins as free training pairs for a small meaning encoder (code -> behaviour vector), no LLM teacher. Compare with a neural text embedding.
3. Use behaviour search as the "memory" of the builder: wish given as cases -> find existing concept in 1,000 functions. T1 used 1,263 inputs; test how it holds with 5-20.

## Safety
All third-party code ran under node --permission (read only inside this project, no writes, no child processes), network modules blocked,
cleared environment, idle priority, one at a time. Network blocking is my own hook, not a full sandbox. No money, no LLM, e2e/ and worldmodel/ untouched.
Extracted bug trees were deleted afterwards.

## Files (night1/a/)
PASS_LINES.md, groups.py, probes.py, run.js (harness), probe.py, mkpool.py, mkp2.py, an1.py (test 1), t2run.py, an2.py, an2b.py (test 2),
fp.jsonl, t2.jsonl (raw results), t1_detail.txt, t1_detail_strict.txt, t2_detail.txt, pool/ (installed packages).

## Web sources checked
https://www.cs.columbia.edu/~suman/docs/trex_final.pdf , https://arxiv.org/pdf/2609.01865 , https://arxiv.org/html/2304.07548v5 ,
https://arxiv.org/html/2312.15302v3 , https://arxiv.org/pdf/2405.20519 , https://arxiv.org/pdf/2607.12104 ,
https://arxiv.org/pdf/1807.00515 , https://libraopen.lib.virginia.edu/public_view/x920fw89s
