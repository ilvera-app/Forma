# PR3 report (2026-11-29)

Official full run (`bash e2e/migrate.sh all`, Git bash; log pr3/out/run_all1.log; table e2e/SUMMARY.md, checked by main).

PROVEN 57 -> 65 of 181. Typed 82 -> 89. Gate pass 110 (same). 20/20 crates build, crate tests 0 fail. No run13 PROVEN lost. Lean kernel untouched.

Plants: no planted bug came out PROVEN. Weak spots: untilde (pv4 plants can't reach callback model; hand plants all UNKNOWN), hexadecimal (random plants all in locked helper; hand plants 2 REFUTED 1 UNKNOWN).

New PROVEN: fast-diff diff_commonPrefix (B1 pv_abs.py), strip-json-comments stripWithWhitespace (B2), querystringify decode+encode (B3), jsonpointer untilde (B4), compare-versions validate (B5), tinyduration parseNum (B6), jsesc hexadecimal (B8). B7: suncalc solarDayTransit/moonTransit typed only. B9 (Rust match on Option): parser token bug fixed after run, not rerun.

Built-in models checked against node with 0 mismatches (toString(radix) 8.8M, URI 6.5M, parseFloat 3.5M+, case 2.2M, semver regex 1.1M). Scripts pr3/tools/rechk/.

Blockers left: array inputs (prover bound 3), loops that grow arrays/objects, any-typed inputs (kind-of, jsesc, minimist), leb128 (bn.js), timeouts (content-type x3, fast-diff x2, ngeohash x4, suncalc x3), range-parser parsePos (clippy NaN loop shape), Math.pow last-bit node vs Rust (rgbToXyz REFUTED; rgbaToLab, ciede2000 blocked) see pr3/FINDINGS.md.

Trust items: pr3/TRUST_ADD.md. Backups: *_before_pr3_*. Resume: pr3/RESUME.md.
