"""Measure how a design and a brief fit together. Keep preference and direction separate."""
from __future__ import annotations

import os,sys
from io import BytesIO
from functools import lru_cache

import numpy as np
from .paths import STUDY,MODELS,sha,read,require,key
from .mind import normalized
from .perception import eyes

AXES=("preference","typography","color_accuracy","spatial_accuracy","color_harmony","visual_hierarchy",
      "mood_and_color_tone")


@lru_cache(maxsize=1)
def language_image():
    os.environ["HF_HUB_OFFLINE"]="1"
    os.environ["TRANSFORMERS_OFFLINE"]="1"
    os.environ["HF_HUB_DISABLE_PROGRESS_BARS"]="1"
    from transformers import CLIPModel
    from tokenizers import Tokenizer
    folder=STUDY/"raw/tiny"
    for name,pin in read(folder/"sources.json").items():
        require(sha(folder/name)==pin["digest"],"Different correspondence model")
    model=CLIPModel.from_pretrained(str(folder),local_files_only=True,use_safetensors=True).eval()
    tokens=Tokenizer.from_file(str(folder/"tokenizer.json"))
    tokens.no_truncation()
    tokens.no_padding()
    return model,tokens,read(folder/"preprocessor_config.json")


@lru_cache(maxsize=32)
def wording(text):
    import torch
    require(type(text)is str and 0<len(text)<=65536,"Missing or oversized brief")
    with torch.inference_mode():
        model,tokenizer,_=language_image()
        ids=tokenizer.encode(text,add_special_tokens=False).ids
        require(0<len(ids)<=4800,"Brief length unsupported")
        chunks=[]
        for i in range(0,len(ids),75):
            seq=[49406]+ids[i:i+75]+[49407]
            chunks.append(seq+[0]*(77-len(seq)))
        vectors=[]
        for batch in torch.tensor(chunks).split(24):
            mask=torch.arange(77)[None,:]<=batch.argmax(1)[:,None]
            hidden=model.text_model(input_ids=batch,attention_mask=mask.long())
            last=hidden.last_hidden_state[torch.arange(len(batch)),batch.argmax(1)]
            vectors.extend(normalized(model.text_projection(last).numpy()))
        return normalized(np.sum(vectors,axis=0,dtype="d"))


@lru_cache(maxsize=48)
def stimulus(raw):
    import torch
    from PIL import Image
    with Image.open(BytesIO(raw))as pic:
        require(pic.width*pic.height<18000000,"Image too large")
    processor,visual=eyes()
    first,tiny=processor.read(BytesIO(raw),(252,252))
    observation=processor.encode(visual,first[None])[0]
    with torch.inference_mode():
        model,_,cfg=language_image()
        other,_=processor.read(BytesIO(raw),(224,224))
        x=torch.tensor(other[None],dtype=torch.float).permute(0,3,1,2)/255.
        x=(x-torch.tensor(cfg["image_mean"])[None,:,None,None])/torch.tensor(cfg["image_std"])[None,:,None,None]
        v=model.vision_model(pixel_values=x)
        item=normalized(model.visual_projection(v.pooler_output).numpy())[0]
    return features(observation,tiny,item)


def features(vision,tiny,pair):
    """Use the same measurements for archived human judgments and newly rendered pages."""
    return dict(patches=np.asarray(vision,dtype="d"),colors=np.asarray(tiny,dtype="d").reshape(-1)/255.,
                visual=normalized(np.asarray(pair,dtype="d")))


def together(stimuli,brief):
    return dict(patches=np.stack([r["patches"]for r in stimuli]),colors=np.stack([r["colors"]for r in stimuli]),
                visual=np.stack([r["visual"]for r in stimuli]),brief=normalized(np.asarray(brief,dtype="d")))


def relative(a):
    x=a-a.mean(0)
    return x/max(1.e-7,np.linalg.norm(x)/np.sqrt(len(x)))


def parts(group,center):
    """Compare alternatives on a common scale. Identities, labels and display order are absent."""
    v=group["visual"]
    a=group["patches"]
    prompt=group["brief"]
    colors=group["colors"]
    context=normalized(prompt-center)
    visual=np.hstack([relative(a[:,i])for i in range(a.shape[1])])
    bare=relative(v)
    image=np.hstack((visual/np.sqrt(5.),.5*relative(colors),.7*bare))
    links=np.hstack((relative(v*context),relative(v*prompt),.45*relative((v@prompt)[:,None]),
                     .45*relative((v@context)[:,None])))
    return dict(appearance=image,composition=np.hstack((image,links*.66)),
                agreement=(v@prompt),contrast=(v@context))


class Taste:
    def __init__(self):
        f=MODELS/"direction.npz"
        self.identity=sha(f)
        require(self.identity==read(f.with_suffix(".json"))["weights"],"Changed preference model")
        with np.load(f,allow_pickle=False)as data:
            self.data={k:data[k]for k in data.files}
        require(tuple(self.data["axes"])==AXES,"Other rating dimensions")

    def assess(self,group):
        x=parts(group,self.data["center"])
        result={}
        for name in ("appearance","composition"):
            scores=x[name]@self.data[name]
            result[name]={axis:column.tolist()for axis,column in zip(AXES,scores.T,strict=True)}
        for name in ("agreement","contrast"):
            result[name]=x[name].tolist()
        return result

    def observe(self,raw,brief):
        joined=together([stimulus(b)for b in raw],wording(brief))
        return self.assess(joined)


def fit(observations,grades):
    center=np.mean([v["brief"]for v in observations],0)
    blocks=[parts(g,center)for g in observations]
    target=np.concatenate(grades)
    weights=dict(center=center,axes=np.asarray(AXES))
    for k in ("appearance","composition"):
        x=np.concatenate([t[k]for t in blocks])
        basis=x@x.T
        columns=[]
        for y in target.T:
            keep=np.isfinite(y)
            kernel=basis[keep][:,keep]
            a=np.linalg.solve(kernel+np.eye(len(kernel))*.80,y[keep])
            columns.append(x[keep].T@a)
        weights[k]=np.stack(columns,axis=1).astype("f")
    return weights
