# PR2 additions to the trusted base (on top of pv4/TRUST.md)

| # | What | Status |
|---|---|---|
| A1 | e2e/pv_glue.py rewrites 3 lines of pv4/rust_p2.py in memory (results file, folders/runtime path, JSON type list). Each line must match exactly once, else UNKNOWN. pv4 files on disk unchanged. | glue, no proof rule changed |
| A2 | The test exe inside each proof is now compiled against the t4 helper library (e2e/runtime/rt4, sha ee2cc724447b59e1 = t4/ty1/rt/rtlib.rs = e2e/runtime/rtlib used by the crates). Before PR2 it was compiled against t3's library, so the tested exe was not the shipped code. | fixes a mismatch |
| A3 | Rust models f_not_lt/gt/le/ge = not(a<b) etc. in IEEE (NaN gives true), same as `partial_cmp != Some(..)`. | exact by reading the 4 Rust lines; no proof used them in run12 |
| A4 | Old PROVEN cache entries reused by run12 only when the text sha is the same and no type has a ',' (old call then passed the same types). | reused, not re-proven |
| A5 | Extra recordings e2e/rec_extra (from pr1, real library, two-pass pinned). Lock = recording sha256 + library source fingerprint. Negative control: one edited byte -> lock false, 0 cases replayed. | checked |
