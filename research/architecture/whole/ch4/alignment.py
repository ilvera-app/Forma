"""Frozen visual/text correspondence for the already exposed designer experiments."""
from sensors import *
import os,time
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
import numpy as np
from pixels import read,torch,normalize
from tokenizers import Tokenizer
from transformers import CLIPModel
EXISTING=ROOT.parent/'preference/raw'
@torch.inference_mode()
def extract():
    assets=load(EXISTING/'assets.json')
    for key,source in load(TINY/'sources.json').items():assert sha(TINY/key)==source['digest']
    model=CLIPModel.from_pretrained(str(TINY),local_files_only=True,use_safetensors=True).eval()
    reader=Tokenizer.from_file(str(TINY/'tokenizer.json'))
    reader.no_padding()
    reader.no_truncation()
    bos=reader.token_to_id('<|startoftext|>')
    eos=reader.token_to_id('<|endoftext|>')
    assert eos==49407 and bos==49406
    print('vision / text dimension',model.config.projection_dim,flush=True)
    prompts=sorted({r['prompt'] for s in ('fit','dev','test') for r in load(EXISTING/(s+'-cases.json'))})
    inputs=[]
    sections=[]
    for j,p in enumerate(prompts):
        brief=p.split('\n\n')[1]
        assert p.startswith('User Intent:') and len(brief)>1
        for group,text in enumerate((brief,p)):
            tok=reader.encode(text,add_special_tokens=False).ids
            for i in range(0,len(tok),75):
                ids=[bos]+tok[i:i+75]+[eos]
                inputs.append(ids+[0]*(77-len(ids)))
                sections.append([j,group])
    features=[]
    for batch in torch.tensor(inputs).split(48):
        output=model.text_model(input_ids=batch,attention_mask=(batch!=0).logical_or(torch.arange(77)[None,:]<=batch.argmax(1)[:,None]).long())
        # Older CLIP config marks EOS as 2. Pool on the actual EOT token explicitly.
        h=output.last_hidden_state[torch.arange(len(batch)),batch.argmax(1)]
        assert torch.allclose(h,output.pooler_output,atol=.0002),model.config.text_config.eos_token_id
        features.append(normalize(model.text_projection(h),dim=-1).numpy())
    text=np.concatenate(features)
    z=np.zeros((len(prompts),2,text.shape[-1]))
    a,b=np.array(sections).T
    np.add.at(z,(a,b),text)
    z/=np.linalg.norm(z,axis=-1,keepdims=True)
    print('briefs',len(prompts),text.shape,flush=True)
    ids=sorted(assets)
    cfg=load(TINY/'preprocessor_config.json')
    visual=[]
    begin=time.time()
    for i in range(0,len(ids),6):
        paths=[EXISTING/assets[k]['image'] for k in ids[i:i+6]]
        imgs=np.stack([read(p,(224,224))[0]for p in paths])
        x=torch.tensor(imgs,dtype=torch.float).permute(0,3,1,2)/255.
        x=(x-torch.tensor(cfg['image_mean'])[None,:,None,None])/torch.tensor(cfg['image_std'])[None,:,None,None]
        h=model.vision_model(pixel_values=x)
        visual.append(normalize(model.visual_projection(h.pooler_output),dim=-1).numpy())
        if i%120==0:print('images',i,round(time.time()-begin,1),flush=True)
    features=np.concatenate(visual)
    assert np.isfinite(features).all() and np.isfinite(z).all()
    digests=[sha(EXISTING/assets[k]['image'])for k in ids]
    target=CACHE/'alignment.npz'
    if target.exists():
        a=np.load(target)
        assert np.allclose(features,a['visual'],atol=1.e-6) and np.allclose(z,a['text'],atol=1.e-6)
    else:np.savez(target,text=z,visual=features,ids=ids,hashes=digests,prompts=prompts)
    put(ROOT/'alignment.json',dict(images=len(ids),prompts=len(prompts),extractor=sha(Path(__file__)),arrays=sha(target),weights=sha(TINY/'model.safetensors')))
    print('extracted',features.shape,flush=True)
if __name__=='__main__':
    assert __debug__
    extract()
