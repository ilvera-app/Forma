time: 2026-12-10T20:28:37.898Z
source: agent-a00f68468183e7baa.jsonl
(helper output, saved verbatim; not owner text)

**Nature paper: not retrieved.** WebFetch on https://www.nature.com/articles/s41586-023-06004-9 returned a 303 redirect to https://idp.nature.com/authorize (a login page). I did not follow it. So I could not read Table 1, the human-benchmark comparison, or any latency numbers. Retrying this URL will hit the same redirect. The paper's Table 1 numbers would need to come from another copy, such as the DOI or an arXiv version, which I have not checked.

**GitHub repo (https://github.com/google-deepmind/alphadev, README):** the repo is archived (read-only since Aug 22, 2024). The README lists these instruction counts:
- `Sort3AlphaDev` sorts 3 elements with 17 instructions
- `Sort4AlphaDev` sorts 4 elements with 28 instructions
- `Sort5AlphaDev` sorts 5 elements with 43 instructions
- `VarSort3AlphaDev` sorts up to 3 elements with 25 instructions
- `VarSort4AlphaDev` sorts up to 4 elements with 57 instructions
- `VarSort5AlphaDev` sorts up to 5 elements with 80 instructions

The README gives no latency figures and no human-benchmark counts.

**Sort3 assembly (https://github.com/google-deepmind/alphadev/blob/main/sort_functions_test.cc):** `Sort3AlphaDev` is an inline-asm function with 17 instruction lines, matching the README. Its first lines are `mov 0x4(%0), %%eax`, `mov 0x8(%0), %%ecx`, `cmp %%eax, %%ecx`, and it ends with `mov %%ecx, 0x4(%0)`. I did not quote the whole body, since you asked for concision.

**Do the counts include loads and stores?** Yes, in this source. The 17 lines include the memory accesses. Three are loads from the buffer (`0x4(%0)`, `0x8(%0)`, `(%0)`) and three are stores back (`0x8(%0)`, `(%0)`, `0x4(%0)`). The file has no comment saying so, so this is my count from the listing, not a stated rule. The same holds for the other functions, which use the same `mov ..., 0x..(%0)` pattern for memory access.
