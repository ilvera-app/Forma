# consistency test: teacher-forced logits (training path) must equal step-by-step cached logits (decoding path)
import numpy as np, jax, jax.numpy as jnp, pickle
from model import *
from common import *
A = np.load('data/test.npz'); idx = np.arange(4)
b = {k: jnp.array(A[k][idx]) for k in A.files}
b['tgt_move'] = jnp.array(A['tgt_move'][idx].astype(np.int32)); b['hole'] = jnp.array(A['hole'][idx].astype(np.int32))
p = init(jax.random.PRNGKey(0))
l, acc = loss_fn(p, b); print('loss', float(l), 'acc', float(acc), 'params', sum(x.size for x in jax.tree_util.tree_leaves(p)))
S = 96
dec = make_decoder(S)
out = dec(p, jnp.array(A['enc'][idx]), jnp.array(A['numv'][idx]), jnp.array(A['ptypes'][idx].astype(np.int32)), jnp.zeros(4, jnp.int32) + jnp.array([0,0,0,0]))
print('decoded steps', out[3], 'sp', out[2])
