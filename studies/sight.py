"""Frozen views of a screen, without identity, annotation or target."""
from __future__ import annotations

from io import BytesIO

import numpy as np
from forma.paths import key,require,sha,read,STUDY
from forma.perception import Population,eyes
from forma.mind import normalized


def stamp():
    from forma import perception
    return key([sha(STUDY/"raw/dino/sources.json"),sha(STUDY/"pixels.py"),sha(perception.__file__),
                Population("visual").identity,sha(__file__)])


def texture(v):
    """Fixed color and local contrast statistics, with no hand-specified good values."""
    image=v.astype("f")/255.
    light=image.mean(-1)
    chroma=image.max(-1)-image.min(-1)
    planes=[light,chroma,*image.transpose(2,0,1)]
    for axis in (0,1):
        diff=np.abs(np.diff(image,axis=axis)).mean(-1)
        planes.extend([diff,diff.mean(0),diff.mean(1)])
    summary=[]
    for a in planes:
        summary.extend([a.mean(),a.std(),*np.quantile(a,(0,.05,.2,.5,.8,.95,1))])
    return np.asarray(summary,dtype="f")


def collect(raw):
    import torch
    from PIL import Image
    model,net=eyes()
    require(0<len(raw)<=32,"Invalid batch")
    for blob in raw:
        require(isinstance(blob,bytes)and len(blob)<12000000,"Supply an encoded screen")
        with Image.open(BytesIO(blob))as im:
            require(im.width*im.height<18000000 and min(im.size)>0,"Outside sensor limits")
    with torch.inference_mode():
        previous=[model.read(BytesIO(f),(308,196))for f in raw]
        standard=model.encode(net,np.stack([a for a,_ in previous]))
        colors=np.stack([b.reshape(-1)for _,b in previous]).astype("f")/255.
        panel=Population("visual")
        views=panel.coordinates([*standard.transpose(1,0,2),colors])
        cold=(views@panel.prior)[:,None]
        # The second pass preserves a typical phone aspect ratio. Its local
        # features are measured before any contrast or appraisal is learned.
        rows=np.stack([model.read(BytesIO(f),(168,322))[0]for f in raw])
        simple=np.stack([texture(a)for a in rows])
        cfg=read(model.DINO/"preprocessor_config.json")
        z=torch.tensor(rows,dtype=torch.float).permute(0,3,1,2)/255.
        x=(z-torch.tensor(cfg["image_mean"])[None,:,None,None])/torch.tensor(cfg["image_std"])[None,:,None,None]
        layers=net(x,output_hidden_states=True)
        mid=torch.nn.functional.normalize(layers.hidden_states[6][:,1:],dim=2)
        final=layers.last_hidden_state
        patches=final[:,1:]
        common=torch.stack([final[:,0],patches.mean(1),patches.std(1),mid.mean(1),mid.std(1)],1)
        local=[]
        for layer in (mid,patches):
            pos=torch.nn.functional.normalize(layer,dim=-1).reshape(len(rows),23,12,-1)
            local.extend([pos[:,:8].mean((1,2)),pos[:,8:16].mean((1,2)),pos[:,16:].mean((1,2))])
            local.extend([pos.mean(1).std(1),pos.mean(2).std(1)])
            local.extend([pos.diff(dim=i).abs().mean((1,2))for i in (1,2)])
        local=torch.stack(local,1)
    return dict(simple=simple,common=common.numpy(),local=local.numpy(),prior=cold.astype("f"),
                views=views.astype("f"),color=colors)
