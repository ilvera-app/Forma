"""Protect past exact results through rehearsal of neural margins before committing a step."""
from .interaction_stream import InteractionStream,torch,accuracy
from .continual_core import F,combine

class Consolidated(InteractionStream):
    def repair(self,anchors,previous):
        # Rehearse all protected inputs jointly. Group by schema so context
        # features stay fixed and the backward pass only trains the residual.
        groups={}
        for packet,prev in zip(anchors,previous,strict=True):
            groups.setdefault(tuple(t.shape[1:] for t in packet),[]).append((*packet,prev))
        cache=[]
        with torch.no_grad():
            for rows in groups.values():
                x,z,q,y,old=combine(rows)
                ctx,base=self.net.features(x,z,q)
                keep=accuracy(old,y)
                if keep.any():
                    margin=(old[keep]*y[keep]).clamp(.035,.2)
                    cache.append((ctx,base,q,y,keep,margin))
        # Fixed-duration training. No alternate models and no test-guided tuning.
        opt=torch.optim.Adam(self.net.delta.parameters(),lr=.0009)
        for j in range(72):
            opt.zero_grad()
            for ctx,base,q,y,keep,margin in cache:
                logits=base+self.net.delta(ctx,q,base)
                gap=(margin-logits[keep]*y[keep]).relu()
                loss=gap.square().sum()/len(y)+.02*F.softplus(-logits*y).mean()
                loss.backward()
            torch.nn.utils.clip_grad_norm_(self.net.delta.parameters(),.5)
            opt.step()
        super().repair(anchors,previous)
