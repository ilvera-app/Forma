"""Observe the benchmark homepages without any instruction outcome, vote, source strength or score."""
from frontier_inputs import P,ROOT,CACHE,query,sha,load,put,sys
from sensors import TINY,DINO
from pixels import read,encode,torch,normalize
from tokenizers import Tokenizer
from transformers import CLIPModel,Dinov2Model
import numpy as np,time,gc
from PIL import Image
def collect(which):
    src=P/('screens'+which+'.json')
    meta=load(src)
    assert meta['conditions']==sha(ROOT/'frontier.md')and meta['code']==sha(ROOT/'screen.cjs')
    out=[]
    for site,ids in meta['rows'].items():
        for i,k in enumerate(ids):
            w,h=[(1360,820),(390,844)][i]
            if k is None:continue
            base=P/'screens'/k
            r=load(base.with_suffix('.json'))
            file=base.with_suffix('.png')
            assert r['image']==sha(file)
            assert r['width']==w and r['height']==h and r['route']==k
            assert Image.open(file).size==(w,h)
            out.append((site,k,file,r))
    return sorted(out,key=lambda r:r[1])
@torch.inference_mode()
def images(items):
    result={}
    for folder in (TINY,DINO):
        for k,r in load(folder/'sources.json').items():assert sha(folder/k)==r['digest']
    net=Dinov2Model.from_pretrained(str(DINO),local_files_only=True,use_safetensors=True).eval()
    t=time.time()
    for w in (1360,390):
        group=[r for r in items if r[-1]['width']==w]
        for j in range(0,len(group),6):
            sub=group[j:j+6]
            size=(308,196) if w==1360 else (196,308)
            dat=np.stack([read(p,size)[0]for site,k,p,r in sub])
            vectors=encode(net,dat)
            for vec,(site,k,file,r)in zip(vectors,sub):
                result[k]=[vec]
            if j%48==0:print('visual',w,j,round(time.time()-t,1),flush=True)
    del net
    gc.collect()
    clip=CLIPModel.from_pretrained(str(TINY),local_files_only=True,use_safetensors=True).eval()
    cfg=load(TINY/'preprocessor_config.json')
    for j in range(0,len(items),6):
        group=items[j:j+6]
        dat=np.stack([read(file,(224,224))[0]for site,k,file,r in group])
        x=torch.tensor(dat,dtype=torch.float).permute(0,3,1,2)/255.
        x=(x-torch.tensor(cfg['image_mean'])[None,:,None,None])/torch.tensor(cfg['image_std'])[None,:,None,None]
        hidden=clip.vision_model(pixel_values=x)
        feats=normalize(clip.visual_projection(hidden.pooler_output),dim=-1).numpy()
        for vec,(site,k,file,r) in zip(feats,group):
            result[k].append(vec)
        if j%48==0:print('content',j,round(time.time()-t,1),flush=True)
    prompts=sorted(query('select task_slug,instruction from briefs where brief_public'))
    tokenizer=Tokenizer.from_file(str(TINY/'tokenizer.json'))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    texts=[];groups=[]
    for name,p in prompts:
        ids=tokenizer.encode(p,add_special_tokens=False).ids
        for j in range(0,len(ids),75):
            seq=[49406]+ids[j:j+75]+[49407]
            texts.append(seq+[0]*(77-len(seq)))
            groups.append(name)
    hidden=[]
    for batch in torch.tensor(texts).split(24):
        mask=(torch.arange(77)[None,:]<=batch.argmax(1)[:,None])
        features=clip.text_model(input_ids=batch,attention_mask=mask.long())
        hidden.append(normalize(clip.text_projection(features.pooler_output),dim=1).numpy())
    return dict(tokens=groups,text=np.vstack(hidden),ids=list(result),signals=np.stack([v[0]for v in result.values()]),
                visual=np.stack([v[1]for v in result.values()]))
def run(which):
    items=collect(which)
    dest=P/('features'+which+'.npz')
    index=ROOT/('signals'+which+'.json')
    if not dest.exists():
        features=images(items)
        assert np.isfinite(features['signals']).all() and np.isfinite(features['visual']).all() and np.isfinite(features['text']).all()
        temp=dest.with_suffix('.partial.npz')
        np.savez(temp,**features)
        temp.rename(dest)
    assert sorted(np.load(dest)['ids'])==[r[1]for r in items]
    put(index,dict(views=len(items),screens=sha(P/('screens'+which+'.json')),extractor=sha(ROOT/'screen_signals.py'),
        pixel_code=sha(ROOT/'pixels.py'),dino=sha(DINO/'model.safetensors'),text_image=sha(TINY/'model.safetensors'),
        data=sha(dest),measurements={k:sha(file.with_suffix('.json'))for _,k,file,_ in items}))
    print(len(items),which,'encoded',flush=True)
if __name__=='__main__':
    assert __debug__
    for tag in sys.argv[1:]:run({'original':'','review':'-review'}[tag])
