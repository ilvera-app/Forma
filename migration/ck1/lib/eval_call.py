"""eval_call.py: teacher-forced check of the CALL tokens. usage: python eval_call.py net.pt data_dir [max_items]
call-node accuracy = share of steps whose true token is CALLk where the net's argmax (over V + KC logits) is that CALLk.
false-call rate = share of non-call steps where the argmax is a CALL token. all-node acc. Prints one JSON line."""
import sys, json, numpy as np, torch
from common import *
import tnet2 as T
torch.set_num_threads(2)
voc = load_vocab(); V = voc.V; NT = voc.NT
net = T.load(sys.argv[1], voc); d = T.DataC(sys.argv[2], voc); n = min(d.N, int(sys.argv[3]) if len(sys.argv) > 3 else 4000)
bm = T.make_masks(voc, 'cpu'); rng = np.random.RandomState(0); tot = dict(call=0, call_ok=0, non=0, false=0, non_ok=0, loss=0.0, steps=0)
import torch.nn.functional as F
with torch.no_grad():
    for a in range(0, n, 200):
        ids = np.arange(a, min(a + 200, n)); b = d.batch(ids, rng, 'cpu', bm, V, NT)
        X, owner, Z, mask, tgt, Tt = T.build_inputs(net, net.dm, b, bm, V, NT)
        lg = net.forward_full(X, net.zproj(Z)[owner], mask, owner, b[5], b[6], Tt); am = lg.argmax(1); isc = tgt >= V
        tot['call'] += int(isc.sum()); tot['call_ok'] += int((am[isc] == tgt[isc]).sum()); tot['non'] += int((~isc).sum()); tot['false'] += int((am[~isc] >= V).sum()); tot['non_ok'] += int((am[~isc] == tgt[~isc]).sum())
        ok = lg.gather(1, tgt[:, None]).squeeze(1) > -1e8; l = F.cross_entropy(lg, tgt, reduction='none'); tot['loss'] += float((l * ok).sum()); tot['steps'] += int(ok.sum())
print(json.dumps(dict(net=sys.argv[1], data=sys.argv[2], items=n, call_steps=tot['call'], call_acc=tot['call_ok'] / max(tot['call'], 1), false_call=tot['false'] / max(tot['non'], 1), noncall_acc=tot['non_ok'] / max(tot['non'], 1), loss=tot['loss'] / tot['steps'])))
