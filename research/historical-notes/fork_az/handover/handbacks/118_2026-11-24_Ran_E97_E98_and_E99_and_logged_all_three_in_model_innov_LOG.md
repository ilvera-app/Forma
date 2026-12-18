time: 2026-11-24T17:23:03.216Z
source: agent-ac839b5ece30b32aa.jsonl
(helper output, saved verbatim; not owner text)

Ran E97, E98 and E99 and logged all three in model/innov/LOG.md. I stopped well short of the 2-hour loop because these three were done in about 30 minutes. I did not start more experiments. I sent a SendMessage to "main" after each one. Nothing outside model/innov/e97 and tsmeasure/rust_repos was edited. Cargo ran with -j 2 only (cargo check on the scratchpad m16c copy), one process at a time.

**New LOG lines**
- **E97, naming from the behaviour table:** Added features from the table rows (input to output relations such as same, strip, nospace, floor, add, len, bool out, plus words in table strings) to the E95 ridge and kNN setup. The library concept names are not in the data, so they were not tested.
  - On the same 475 held-out repo concepts, ridge token F1 goes 0.109 (E95 re-run) to 0.134 with the table; table alone gives 0.120.
  - kNN F1 goes 0.105 to 0.122, and no-twin ridge 0.049 to 0.074.
  - Exact nearest-name match goes 0.6% to 1.7%.
  - It is a small real gain but still far from usable. Most tables are record or bool, with no string meaning.
- **E98, Rust style:** I cloned itertools, heck, num-traits, smallvec, unicode-segmentation, memchr, semver and hashbrown into tsmeasure/rust_repos (read-only, never built). I compared them with r8's real1, m16c, control and coreops using a regex-based stats script, so the numbers are approximate. Function length is not a gap (median 3 vs 3-8). The 5 biggest gaps:
  1. **Modules.** 97% of real1 files hold one function (real crates 0-4%). Median file is 7 lines (real 63-967). There are no struct, enum or impl blocks (real 1-6 and 2-21 per file).
  2. **Types.** 99% of real1 signatures are f64-only (real about 0%). There is no Option or Result, no `&` parameters and no generics.
  3. **Names.** Share of distinct names is 0.11 in real1 and 0.23 in m16c (real 0.37-0.70). 38% of m16c names are generic (`_group_N`).
  4. **Mutation.** `let mut` per function is 2.05 in real1, 1.17 in m16c and 35 in coreops (real 0.01-0.53). There is no `?` and no match.
  5. **Clone and iterators.** m16c has 0.67 clones per function (real at most 0.15), and almost no iterator chains.
  - **Rewrite test:** I tried a naive clone-to-borrow rewrite on a scratchpad copy of m16c (96 functions, 654 call arguments). It gave 325 compile errors, so it did not close the gap. A rewrite guided by compiler errors, one function at a time, is an untested proposal. Gaps 1-4 are design choices, not rewrites, so no proven rewrite closes them.
- **E99, architecture rules with no training:** Run on the E96 rows (39 repos).
  - A function with exactly one caller sits in its caller's file 52.1% of the time (165 cases), against 2.4% for a random pick.
  - Grouping by (first-parameter type, output type) gives ARI 0.130, against 0.119 for the E96 learned model.
  - Both rules give a readable reason for each placement. The absolute level is still weak.

**Top 3**
1. The gaps in generated Rust are mostly structure: modules, types and names. They are not function length or small rewrites. This agrees with E95 and E96. The module, type and name layout has to be designed or learned, not polished afterwards.
2. Free, explainable placement rules already match the learned grouping. These are "single-caller helper becomes a private function next to its caller" and "functions on type T become one module or impl". This is the best next step, and combining it with the E96 features is untested.
3. Naming from the behaviour table helps only slightly (F1 0.109 to 0.134). A real naming step needs the library concept names or a language-model step.

**Files**
- C:\Users\ilver\Desktop\AI\model\innov\LOG.md
- C:\Users\ilver\Desktop\AI\model\innov\e97\ (prep.py, e97.py, out.txt, style.py, style_out.txt, style.json, refrw.py, e99.py)
- C:\Users\ilver\Desktop\AI\tsmeasure\rust_repos\
