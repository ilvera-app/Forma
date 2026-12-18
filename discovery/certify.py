"""A certificate must cover every compatible projection, including every unobserved table entry."""
from .possible import codes,vocabulary
from forma.paths import require
import numpy as np,itertools
ALL=np.array(list(itertools.product([-1,1],repeat=8)),dtype=np.int8)

def forced(x,y,queries,bound):
    """1 or -1 means forced in the bounded class. 0 means at least two explanations."""
    observed=codes(x)
    query=codes(queries)
    d=x.shape[1]
    require(0<bound<=6 or bound>=d,"unsupported bound")
    masks,width,_=vocabulary(d)
    if bound>=d:masks=np.array([(1<<d)-1])
    else:
        # Every smaller rule is also a rule on some superset of this width.
        masks=masks[width==bound]
    out=np.zeros((len(query),y.shape[1]),np.int8)
    for j in range(y.shape[1]):
        pos=y[:,j]>0
        diff=(observed[pos,None]^observed[~pos][None,:]).ravel()
        viable=masks
        for v in np.unique(diff):
            viable=viable[(viable&v)!=0]
            if not len(viable):return None
        # A query must share its projected input with an observation for
        # every compatible mask. Those observations must have the same sign.
        for sign in (-1,1):
            evidence=observed[y[:,j]==sign]
            remaining=np.arange(len(query))
            for v in viable:
                matched=np.isin(query[remaining]&v,evidence&v,kind="sort")
                remaining=remaining[matched]
                if not len(remaining):break
            out[remaining,j]=sign
    return out

def certify(x,y,r,actions,mid,ratings,bound):
    kept=np.where(ratings[:,1]>0)[0]
    if not len(kept):return [],"no viable first move"
    q=np.column_stack([np.repeat(mid[kept],len(actions),0),np.tile(actions,(len(kept),1))])
    state=forced(x,y,q,bound)
    if state is None:return [],"transition class refuted"
    goal=forced(y,r,ALL,bound)
    if goal is None:return [],"preference class refuted"
    compatible=((ALL[None]==state[:,None])|(state[:,None]==0)).all(2)
    require(compatible.any(1).all(),"empty forecast")
    success=(goal==1).all(1)
    ok=~compatible[:,~success].any(1)
    return [(int(kept[i//len(actions)]),int(i%len(actions)))for i in np.flatnonzero(ok)],"checked"
