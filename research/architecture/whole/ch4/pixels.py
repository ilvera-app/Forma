"""Frozen visual boundary. Receives only PNG/JPEG pixels, no votes, names as data or captions."""
import os
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
from supply import *
from PIL import Image,ImageOps
import numpy as np,torch,time
from torch.nn.functional import normalize
torch.set_num_threads(1)
def files(tag):
    if tag=='pages':
        root=CACHE/'calista'
        manifest=load(root/'sources.json')
        return [(f,root/f,rec['digest']) for f,rec in manifest.items() if f.endswith('.png')]
    if tag=='design':
        path=ROOT.parent/'preference/raw/images'
        return [(str(int(p.stem)),p,sha(p)) for p in sorted(path.glob('*')) if p.suffix in ('.png','.jpg','.jpeg')]
    if tag=='mobile':
        path=ROOT.parent/'taste/raw/screens'
        return [(p.stem,p,sha(p)) for p in sorted(path.glob('*')) if p.suffix in ('.png','.jpg','.jpeg')]
    raise ValueError(tag)

def read(p,dims):
    with Image.open(p)as original:
        original=ImageOps.exif_transpose(original)
        if 'A' in original.getbands() or 'transparency' in original.info:
            rgba=original.convert('RGBA')
            original=Image.new('RGB',rgba.size,'white')
            original.paste(rgba,(0,0),rgba.getchannel('A'))
        img=original.convert('RGB')
        tiny=img.resize((16,12),Image.Resampling.BOX)
        px=img.resize(dims,Image.Resampling.BICUBIC)
        return np.asarray(px),np.asarray(tiny)
@torch.inference_mode()
def encode(net,x):
    h=torch.tensor(x,dtype=torch.float).permute(0,3,1,2)/255.
    cfg=load(DINO/'preprocessor_config.json')
    z=(h-torch.tensor(cfg['image_mean'])[None,:,None,None])/torch.tensor(cfg['image_std'])[None,:,None,None]
    hidden=net(z,output_hidden_states=True)
    mid=normalize(hidden.hidden_states[6][:,1:],dim=2)
    last=hidden.last_hidden_state
    detail=last[:,1:]
    return torch.stack([last[:,0],detail.mean(1),detail.std(1),mid.mean(1),mid.std(1)],1).numpy()

def run(net,tag):
    w,h={'pages':(308,196),'design':(252,252),'mobile':(168,322)}[tag]
    items=files(tag)
    dest=CACHE/('visual-'+tag+'.npz')
    if dest.exists():
        archive=np.load(dest)
        assert list(archive['ids'])==[x[0] for x in items]
        assert list(archive['hashes'])==[x[2] for x in items]
        return
    print(tag,len(items),flush=True)
    start=time.time()
    records=[]
    rgb=[]
    for i in range(0,len(items),6):
        group=items[i:i+6]
        assert all(sha(p)==digest for name,p,digest in group)
        x,y=zip(*(read(p,(w,h)) for _,p,_ in group))
        rgb.extend(y)
        records.append(encode(net,np.stack(x)))
        if i%120==0:print(tag,i,'s',round(time.time()-start,1),flush=True)
    output=np.concatenate(records)
    assert np.isfinite(output).all()
    assert len(set(i[0] for i in items))==len(items)
    first=encode(net,np.stack([read(items[0][1],(w,h))[0]]))
    delta=float(np.max(np.abs(first-output[0])))
    assert np.allclose(first,output[0],atol=.0002,rtol=.0001),delta
    temp=dest.with_suffix('.partial.npz')
    np.savez(temp,ids=[i[0] for i in items],hashes=[i[2] for i in items],signals=output,rgb=rgb)
    temp.rename(dest)
    put(ROOT/('visual-'+tag+'.json'),dict(count=len(items),shape=list(output.shape),size=[w,h],weights=sha(DINO/'model.safetensors'),cache=sha(dest),extractor=sha(Path(__file__)),single_batch_max=delta))
    print(tag,'done',flush=True)
if __name__=='__main__':
    assert __debug__
    for key,source in load(DINO/'sources.json').items():assert sha(DINO/key)==source['digest']
    from transformers import Dinov2Model
    net=Dinov2Model.from_pretrained(str(DINO),local_files_only=True,use_safetensors=True).eval()
    for tag in sys.argv[1:]:run(net,tag)
