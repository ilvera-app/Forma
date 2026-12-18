"""Fit one set encoder. Torch stays out of the running engineer."""
from __future__ import annotations

from collections import Counter
import math
import numpy as np
from .mind import DEPTH, WIDTH, KINDS, VERSION, Lesson, Mind, pack
from .paths import key, require, read, sha


def flatten(lessons):
    offsets = np.r_[0, np.cumsum([v.size for v in lessons])]
    return np.vstack([v.x for v in lessons]), np.hstack([v.y for v in lessons]), offsets


def save_lessons(path, lessons):
    x, y, offsets = flatten(lessons)
    pack(path, x=x, y=y, offsets=offsets, kinds=[r.kind for r in lessons], groups=[r.group for r in lessons],
         sources=[r.source for r in lessons], scales=[r.scale for r in lessons])


def load_lessons(path):
    with np.load(path, allow_pickle=False) as f:
        x, y, offsets = f["x"], f["y"], f["offsets"]
        values = zip(f["kinds"].tolist(), f["groups"].tolist(), f["sources"].tolist(), f["scales"].tolist(),
                     offsets[:-1], offsets[1:], strict=True)
        return [Lesson(k, g, x[i:j], y[i:j], s, rate) for k,g,s,rate,i,j in values]


def fit(lessons, seed=18403, steps=850, batch=48, initial=None, architecture="shared",
        log=None, teacher_weights=None, rate=None):
    """Sample complete situations, balance the question families, reuse the full gradient.

    A group's answer remains a vector. When more than one alternative works,
    labels for the others are not changed into negative observations.
    """
    import torch
    import torch.nn.functional as F
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    require(steps > 0 and lessons, "Empty practice")
    xx, yy, starts = flatten(lessons)
    kinds = np.array([KINDS.index(r.kind) for r in lessons])
    which = sorted(set(kinds))
    n = len(lessons)
    counts = np.bincount(kinds)
    weights = np.array([r.scale for r in lessons], dtype="d")
    if teacher_weights is not None:
        weights *= np.asarray(teacher_weights)
    require((weights > 0).all() and np.isfinite(weights).all(), "Invalid teacher weights")
    for k in which:
        weights[kinds==k] /= weights[kinds==k].sum()
    weights /= weights.sum()
    if initial is None:
        # Keep rare but large channels bounded before the first graph update.
        mean = xx.mean(0, dtype="d").astype("f")
        inverse = 1 / np.maximum(xx.std(0, dtype="d").astype("f"), .12)
    else:
        mean, inverse = initial.w["mean"], initial.w["inverse"]
    x = torch.from_numpy(np.clip((xx-mean)*inverse, -7, 7))
    y = torch.from_numpy(yy)
    arrays = {}
    def param(name, shape, gain=1.):
        if initial is not None:
            t = torch.from_numpy(initial.w[name].copy())
        elif len(shape) == 1 or gain == 0:
            t = torch.zeros(shape)
        else:
            t = torch.randn(shape) * (gain/math.sqrt(shape[0]))
        arrays[name] = torch.nn.Parameter(t)

    param("first", (WIDTH, DEPTH))
    param("questions", (len(KINDS), DEPTH), .6)
    param("offset", (DEPTH,))
    for name in ("self", "interact", "average", "maximum", "refine"):
        param(name, (DEPTH, DEPTH), .55 if name != "refine" else .85)
    param("bias", (DEPTH,))
    param("shift", (DEPTH,))
    param("out", (DEPTH,))
    param("prior", (1,))
    a = arrays
    opt = torch.optim.AdamW(a.values(), lr=rate or (.003 if initial is None else .0009), weight_decay=.003)
    sizes = np.diff(starts)
    rolling = []
    def network(u, ids, mask):
        z = torch.tanh(u @ a["first"] + a["questions"][ids,None,:] + a["offset"])
        mean = (z * mask[:,:,None]).sum(1,keepdim=True)/mask.sum(1)[:,None,None]
        high = z.masked_fill(~mask[:,:,None], -torch.inf).amax(1,keepdim=True)
        if architecture == "local":
            mean = mean*0
            high = high*0
        local = z @ a["self"] + (z * mean) @ a["interact"]
        summary = mean @ a["average"] + high @ a["maximum"]
        h = torch.tanh(local + summary + a["bias"]) + z
        embedding = torch.tanh(h @ a["refine"] + a["shift"])
        return embedding @ a["out"] + a["prior"]

    for i in range(steps):
        if i == int(.8*steps):
            for group in opt.param_groups:
                group["lr"] *= .3
        # Bucket by size after sampling, preserving whole alternatives and equal family effort.
        if i % 8 == 0:
            ids = rng.choice(n, size=batch*8, replace=True, p=weights)
            order = np.argsort(sizes[ids]+rng.random(len(ids))*3)
            blocks = ids[order].reshape(8,batch)[rng.permutation(8)]
        selected = blocks[i%8]
        width = int(sizes[selected].max())
        mask0 = np.arange(width)[None,:] < sizes[selected,None]
        index = torch.from_numpy(np.where(mask0, starts[selected,None]+np.arange(width), 0))
        mask = torch.from_numpy(mask0)
        target = y[index]*mask
        score = network(x[index], torch.from_numpy(kinds[selected]), mask)
        # A binary event loss plus a ranking term where the observed set distinguishes alternatives.
        independent = F.binary_cross_entropy_with_logits(score, target, reduction="none")
        event = (independent*mask).sum(1)/mask.sum(1)
        probability = score.masked_fill(~mask, -1.e6).log_softmax(1)
        ideal = target / target.sum(1, keepdim=True).clamp(min=1)
        informative = (target.sum(1)>0) & (target.sum(1)<mask.sum(1))
        ranking = -(ideal*probability).sum(1)*informative
        loss = (event + .55*ranking).mean()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(a.values(), 2., error_if_nonfinite=True)
        opt.step()
        rolling.append(float(loss.detach()))
        if log is not None and (i+1) % max(steps//5,1) == 0:
            log(dict(step=i+1, loss=round(float(np.mean(rolling[-100:])),6)))

    meta = dict(version=np.array(VERSION), kinds=np.array(KINDS), mean=mean, inverse=inverse)
    model = Mind(w={**meta, **{k:v.detach().numpy().copy() for k,v in a.items()}})
    peek = lessons[0]
    with torch.inference_mode():
        actual = network(x[None,:peek.size], torch.tensor([kinds[0]]),
                         torch.ones((1,peek.size),dtype=torch.bool))[0].numpy()
    compact = model.read(peek.kind,peek.x,no_context=architecture=="local")
    error = float(np.max(np.abs(actual-compact.logits)))
    require(error < .0001,"Exported reader differs from trained model")
    stats = dict(seed=seed, steps=steps, batch=batch, groups=len(set(r.group for r in lessons)),
                 parameters=sum(t.numel() for t in a.values()), families=dict(Counter(r.kind for r in lessons)),
                 decisions=len(lessons), alternatives=len(x), output_error=error, architecture=architecture,
                 first_loss=float(np.mean(rolling[:50])), last_loss=float(np.mean(rolling[-50:])))
    return model, stats
