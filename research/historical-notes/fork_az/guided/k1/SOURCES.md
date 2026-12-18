# K1 source survey (research; ESTIMATE = my judgment, not measured)
Read this session: hugovk.dev/top-pypi-packages (15,000 top PyPI projects, monthly JSON, free); tc39/test262 GitHub page (over 50,000 test files, runners for Node/Python/C++/.NET, licence file not shown by the fetch);
rosettacode.org Copyrights page (GFDL 1.2/1.3: not compatible with most software licences, needs contributors' OK outside GFDL);
crates.io data-access search result (API: 1 request/second, descriptive user-agent; a daily DB dump exists; crates come from static.crates.io);
Exercism python track search (MIT licence, example solutions + tests per exercise). The rest is from my own knowledge (cutoff June 2026), marked ESTIMATE.

| source | what it is | runnable on this CPU | licence/safety | diversity vs npm text functions | verdict |
|---|---|---|---|---|---|
| PyPI pure wheels (py3-none-any) | ~15k top projects, unzip only, no install | yes, plain python | mixed (MIT/BSD/Apache mostly, some GPL): store licence per unit; code runs only in sandbox; wheel unzip, no setup.py | new language world; many text helpers (inflect, slugify, dateparser-like, markdown, pygments, docutils); only ~10-15% of functions take one text input (measured below) | CHOSEN: easiest, no new toolchain, same fingerprint |
| crates.io | Rust crates, db-dump + static.crates.io | needs rustc/cargo here (not installed?) and compile time; ESTIMATE 5-30 s per crate | MIT/Apache mostly; build.rs runs code = unsafe | strong typing: few text->text free functions; high compile cost | later, if a Rust toolchain is added |
| Go modules | proxy.golang.org zips | needs go toolchain | BSD/MIT mostly | few plain string functions; good for 'strings'-like | later |
| language stdlib test suites (CPython Lib/test, node test/) | tests + code | yes | PSF / MIT | the code is the stdlib itself (already knowledge in the engine); tests give expected outputs = extra verification, not new functions | use as VERIFIER, not as source |
| Rosetta Code | ~1,200 tasks x many languages, small programs | yes (many are scripts with output, not functions) | GFDL: not compatible with most licences: use fingerprints only, do not redistribute text | task = same behaviour in many languages: great for 'many programs, one behaviour' (same class, not new class) | good for TESTS of agreement, low volume |
| Exercism tracks | ~100 exercises/track x ~70 tracks, MIT, tests with canonical-data | yes | MIT | ~100 distinct behaviours (hamming, anagram, bob, etc): tiny but exactly specified with tests | tiny, good gold set |
| competitive programming sets (CodeContests, APPS, TACO) | millions of solutions with tests | yes (stdin/stdout programs) | mixed, datasets large (tens of GB) | huge number of solutions, few distinct behaviours (thousands of problems); stdin programs, not functions | wrong shape for 'one text input -> answer' unless wrapped; behaviour classes ~ #problems |
| Stack Overflow / The Stack code dumps | snippets, no tests | partly | CC BY-SA (SO), mixed (Stack) | diverse but no verification, many do not run | quality gate would reject most; ESTIMATE <15% usable |
| test262 / web-platform-tests | conformance of JS builtins/DOM | test262 yes (node), WPT needs a browser | BSD | behaviours of language builtins (String.prototype etc): these ARE the 'spec knowledge', 50,000 files, mostly assertions not functions | good VERIFIER of the JS engine side; low new text-function yield |
| MDN examples | tiny snippets | yes | CC0 / MIT | few hundred, outputs in comments | tiny gold set |
| Lean / Mathlib | proofs | needs Lean build (hours, GBs) | Apache | different kind of knowledge (proofs), not behaviours | different line |
| Linux-kernel style C libs | C | need compiler | GPL | not text functions | no |
| npm (current G2) | what we have | yes | mixed | diminishing: last chunks give 30-50 new units per 80 packages | already running |

Why PyPI: it is the biggest untouched pool of text functions that needs NO new toolchain, it is in a different language world (different stdlib, different habits: str methods, re, textwrap, unicodedata), and it uses the same fingerprint (probe inputs, same serializer), so units are comparable to the npm pool.
