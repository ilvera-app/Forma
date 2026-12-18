# gpu/ : G1, the learned decoder made GPU-ready

What is here
- lib/tnet.py       PyTorch port of the tree decoder (same architecture as model/m16c/net.py; layers=2 is the numpy net exactly). `--dev cpu|cuda`.
- lib/train_t.py    training (one command, any size: --H hidden size, --layers, --steps, --B items per batch, --data all[:N]).
- lib/eval_held.py  held-out sampling-loop score (same loop as M16b/M16c).
- lib/prep_fact.py  factory output -> training arrays (dedupe, hold-out by structure, spec vectors).
- factory/factory.ts  DATA FACTORY (node). factory/check_b.ts, check_amb.ts = independent checks of the data.
- loop/             whole-project loop copy (E114a setup) that accepts a torch net; loop/run_loop.sh TAG NET.pt.
- data/             types.json, elems.json, held.pkl, reallib.jsonl, net_B.npz (numpy reference), real_compact.pkl (made once).
- run_gpu.sh        the one command.

Run
- Smoke test on CPU (about 10 minutes): `bash gpu/run_gpu.sh smoke`
- On the rented GPU box (needs python, torch, numpy, node 24; copy the whole `AI/gpu` and `AI/toyworld` folders):
  `DEV=cuda H=<h> LAYERS=<l> STEPS=<n> B=256 NSHARD=<cores> NPER=<items> bash gpu/run_gpu.sh train`
  It writes `gpu/runs/gpu_run.pt` (and a `.json` with held-out loss by size bucket).
- Back on this PC (evaluation needs node + the AI folder): `bash gpu/run_gpu.sh eval gpu/runs/gpu_run.pt`
  (held-out sampling-loop score + whole-project learned-only run, hand pool OFF).
- CPU rule here: eval scripts set Idle priority themselves; keep at most 2 jobs.

Notes
- Training batches are built on the device from integer arrays; masks are computed from the type tables (checked equal to the numpy masks).
- Windows paths are written in loop/run_loop.sh and gen.py (NODE_MODULES env var overrides the node_modules path).

## Two additions asked by the main session (E119) - STATUS: NOT BUILT, planned
(a) `call <project function>` tokens: the decoder vocabulary (lib/m16lib.py Vocab) has NO call token and the factory writes only core1 ideas (no calls), so half of the hand-pool rescues cannot be written by this decoder. To add: a token `CALL:k` (k = index of a callee in the project scope list), its kids = the callee's argument types, the callee's signature and spec vector as extra input features (a second Z block), factory items that include callee functions in scope (graft step already renames free variables; extend it to insert calls to library functions with tables from our evaluator). Changing the vocabulary changes Dn/V: needs a retrain, so do it BEFORE the GPU run.
(b) distillation stage (planned, stage 2 of the GPU plan): run the whole-project loop with the hand pool ON on many projects, log every hand-pool rescue (leaf expression + cut children, with the table) as training pairs, add them to data/all with a high weight, retrain/fine-tune. Note E119: 97 pairs alone gave no gain, so the target is thousands of pairs, mixed with the factory data.
