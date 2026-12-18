time: 2026-12-05T23:49:19.355Z
source: agent-ae3df25e6d7926468.jsonl
(helper output, saved verbatim; not owner text)

Done. No breakthrough. Full report: C:\Users\ilver\Desktop\AI\night1\a\REPORT.md (pass lines, written before any probe output: C:\Users\ilver\Desktop\AI\night1\a\PASS_LINES.md).

**8 ideas, all PROPOSALS.** The report says how each would work, why it may be impossible, and whether it already exists. Some "exists" notes are from memory or a short search, and are marked or limited as such.
1. Distinction mind (a function = which inputs it tells apart).
2. Bugs as scratches on a symmetry.
3. Influence field as the code.
4. History sculpting.
5. Meaning as physics.
6. Fix by bending inputs (already exists).
7. Diffuse example runs, then fold them into code.
8. Store only the borders where behaviour changes.

**Test 1, distinction mind: 3 of 4 lines pass, so the full idea is NOT supported.**
- Setup: 1,075 real functions from 373 npm packages; 79 queries in 20 hand-named concept groups. The task was to find a same-concept function from another library.

| way of storing a function | found in top 5 |
|---|---|
| distinctions only (the idea) | 72% |
| raw outputs | 84% |
| source text (simple word overlap) | 22% |
| shuffled control | 3% |

- PASS: top 5 at least 50%; better than shuffled; better than text.
- FAIL: better than raw outputs. The new twist, throwing away output values, did not help.
- The two behaviour methods fail on different cases. Distinctions are blind on query-string parsers (rank about 340-400, raw outputs 1-2). They win on strip-comments (rank 1 against 55).
- Limits: the text baseline is not a neural embedding. Only one-string-input functions. I chose the groups and the probe strings. Finding code by behaviour is already known.

**Test 2, near-laws on real bugs: 1 of 2 lines pass. Not worth building as is.**
- Setup: 97 functions from 69 real bugs (bd2 + bd3) where generic strings showed the bug.
- Share of 10 suspect inputs that hit the bug: random 3.2%, near-laws 6.6%, dumb "rarest kind of output" rule 6.6%.
- PASS: better than random. FAIL: better than the dumb rule.
- Only 3 functions had 3 or more of the 10 suspects on the bug.

**Next steps (untested proposals):**
- Store distinctions and outputs together, tested on new groups.
- Use the behaviour twins as free training pairs for a small code-to-meaning encoder with no LLM teacher.
- Use behaviour search over existing concepts as the builder's memory, with only 5-20 example cases.

**Things to know:**
- j1's env folders were being deleted while I ran, so I installed my own pool of 955 npm packages (install scripts off) in C:\Users\ilver\Desktop\AI\night1\a\pool. night1/a is about 170 MB.
- Third-party code ran under node --permission with no writes and no child processes, and a cleared environment. Network blocking was my own hook, not a full sandbox.
- No node processes from night1/a were left running. No money or LLM teacher used; e2e/ and worldmodel/ were not changed.
- Raw results and case listings: C:\Users\ilver\Desktop\AI\night1\a\t1_detail.txt and C:\Users\ilver\Desktop\AI\night1\a\t2_detail.txt.

Sources checked:
- [TREX](https://www.cs.columbia.edu/~suman/docs/trex_final.pdf)
- [ExecRetrieval](https://arxiv.org/pdf/2609.01865)
- [MR-Scout](https://arxiv.org/html/2304.07548v5)
- [GenMorph](https://arxiv.org/html/2312.15302v3)
- [Diffusion on syntax trees](https://arxiv.org/pdf/2405.20519)
- [TraceSynth](https://arxiv.org/pdf/2607.12104)
- [Software repair bibliography](https://arxiv.org/pdf/1807.00515)
- [Data diversity](https://libraopen.lib.virginia.edu/public_view/x920fw89s)
