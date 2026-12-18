"""Rank a plan and report what is actually forced by the observations."""
import argparse
import json
import numpy as np
import torch
from forma.paths import require
from .possible import propose
from .verify_plans import final_stage, A
from .certify import certify
from .concept_joint import load_joint


def signed(v, shape):
    v = np.asarray(v)
    require(v.shape == shape and np.isin(v, [-1, 1]).all(), "expected signed bits " + str(shape))
    return v.astype(np.float32)


@torch.inference_mode()
def recommend(model, data, observe, bound=12, seed=812):
    """observe(indices) returns intermediate states and judgments after reset.
    Only pass a smaller bound when guaranteed externally for both functions.
    The returned hypothesis is never authorized for automatic execution.
    """
    require(bound in [1, 2, 3, 4, 5, 6, 12], "unsupported dependency limit")
    x, y, r, start = [signed(v, s) for v, s in zip(data, [(24,12),(24,8),(24,2),(8,)], strict=True)]
    estimates, _ = propose(model, x, y, r, start, A, seed)
    order = np.argsort(-estimates["hybrid"].reshape(16, 16).max(1))[:4]
    mid, ratings = observe(order.copy())
    mid, ratings = signed(mid, (4,8)), signed(ratings, (4,2))
    first = np.column_stack([np.tile(start, (4,1)), A[order]])
    updated = [np.vstack(pair) for pair in [(x, first), (y, mid), (r, ratings)]]
    valid, reason = certify(*updated, A, mid, ratings, bound)
    result = dict(probed=order.tolist(), max_dependencies=bound, check=reason,
                  certified_count=len(valid), conditional_plan=None, hypothesis=None)
    kept = np.flatnonzero(ratings[:,1] > 0)
    if not len(kept):
        return result
    u = np.column_stack([np.repeat(mid[kept],16,0), np.tile(A,(len(kept),1))])
    success, preserve = final_stage(model, *updated, u, seed+341)
    rank = np.argsort(-(success + .12*preserve))
    for k in rank:
        i, j = int(kept[k//16]), int(k%16)
        plan = [int(order[i]), j]
        if result["hypothesis"] is None:
            result["hypothesis"] = plan
        if (i, j) in valid:
            result["conditional_plan"] = plan
            break
    return result


def demo():
    from .proof_trial import instance, KINDS, judge
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--world", choices=KINDS, default="local")
    p.add_argument("--seed", type=int, default=101)
    p.add_argument("--bound", type=int, default=12)
    args = p.parse_args()
    torch.set_num_threads(1)
    data, step, rate = instance(args.world, args.seed)
    def observe(ids):
        next_states = step(np.column_stack([np.tile(data[-1],(len(ids),1)), A[ids]]))
        return next_states, rate(next_states)
    result = recommend(load_joint(), data, observe, args.bound)
    print(json.dumps(result, indent=2))
    _, oracle = judge((data, step, rate))
    for key in ["hypothesis", "conditional_plan"]:
        if result[key] is not None:
            i,j = result[key]
            print(key, "verified by simulator after prediction", bool(oracle[16*i+j]))


if __name__ == "__main__":
    demo()
