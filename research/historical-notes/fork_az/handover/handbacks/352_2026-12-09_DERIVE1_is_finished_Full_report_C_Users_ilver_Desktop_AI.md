time: 2026-12-09T13:11:39.695Z
source: agent-aef02624bbff035fe.jsonl
(helper output, saved verbatim; not owner text)

DERIVE1 is finished. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\derive1\REPORT.md. The pass lines are in PASS_LINES.md in the same folder. A line was appended to fork_az/MASTER.md section 6. Nothing outside derive1 was changed.

**What I built.** A partial interpreter (interp.js, interp2.js). It is my own tree-walker, run under `node --permission`. The function text is only parsed, never run directly. It executes builtins plus the helpers and constants that sit in the same unit file. Anything it does not know is marked UNKNOWN, and an UNKNOWN branch stops the run. It uses no labels and nothing is learned.

**Caveat on the headline number.** This is "run the code with a restricted interpreter". It is not a learned model and not prediction without reading the code. The pass lines are met literally, but the mechanism is execution.

**Verdicts, no-twin set (5,182 functions, same folds as PRED1):**

| Line | Result | Verdict |
|---|---|---|
| P1: no-twin exact >= 20%, range above PRED1 best | 92.2% [88.6, 94.5] (parts level 3) vs PRED1 F6 10.3% [9.2, 11.5]. Informative positions only: 92.0%. | PASS, literal |
| P2: property accuracy +5 over F4 | Mean over 7 labels 0.787 -> 0.980 (+19.3); every label gains. | PASS, but not clean (see below) |
| Curve slope per doubling >= 2.8 | Derive part 0.00. Hybrid with lookup fallback +0.01 [-0.01, +0.03]. Lookup alone on no-twin +0.50. | FAIL as written |
| Idea 2: type/length constraints on lookup | Exact 10.32 -> 10.10; AUC unchanged (.845); calibration unchanged. | FAIL |
| Idea 3: synthesis from 2 revealed pairs + pieces | 51 of 4,655 no-twin functions (1.1%) verified on 480 inputs and 200 fresh inputs. 18 of the 51 used a library unit. No pass line was set. | small |

**Where the P2 labels are not clean.** I read output types from the stored outputs at the positions the interpreter understood. The derived string equals the stored one at 99.5% of those positions. At the other 0.5% I still used the stored type, a small leak. The interpreter does not emit types yet.

**Other numbers**
- **Exact match on no-twin by parts level:**

| Variant | Exact on no-twin |
|---|---|
| Level 1 (builtins + unit helpers), abort | 79.6% |
| Level 1, unknown branch assumed false | 81.7% |
| Level 1, unknown branch assumed true | 81.1% |
| Level 2 (+ typed arrays, URL, Buffer, Intl and similar) | 84.2% |
| Level 3 (+ classes, `new`, prototype) | 92.2% |
| Level 3, function text only (no unit helpers) | 41.5% [37.5, 45.3] |

- **Fidelity:** 99.5% right at positions the interpreter understands (no-twin 99.2%). It understands 92.7% of no-twin positions.
- **Confidence flag:** "understood" has AUC 0.95 and ECE 0.0007. Lookup alone has AUC 0.845, ECE 0.26 raw, 0.015 after Platt.
- **Controls:** a shuffled control (each function gets another's derived outputs) drops to 1.9%. There is no leak path, since derive uses no labels.
- **Curve:** the derive part needs no libraries, so its curve is flat. This is why the slope line fails.
- **Synthesis:** two revealed pairs matched 856 candidates, but only 51 survived the 480-input check.
- **Why the rest fails:** 693 of 10,109 functions are not fully understood. The main causes are an unknown branch (266, plus 52 at load), outside calls, `.constructor` access, step-cap loops, and private fields.
- **Understood but wrong:** about 48 functions. Causes are `Math.random`, strict-mode differences (my interpreter is sloppy mode), and classes extending Node core classes.
- **Not done:** derived idempotent and length-preserving labels, and guess policies at level 3.

**Files** (all in C:\Users\ilver\Desktop\AI\fork_az\guided\derive1):
- Interpreters and runners: interp.js, interp2.js, synth.js, synth.py, run_interp.py.
- Analysis: evalder.py, constr.py, props.py, curve.py, fail.py, fid.py, base.py.
- Output: out/interp_*.jsonl and the out/*.txt result files.
