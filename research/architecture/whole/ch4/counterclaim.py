"""Independent frozen inference features. No target, role answer, actor, project or time as input."""
from sensors import *
import os,time
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
from language import SCOPE,PAIRS,torch,tokenizer,words,batchkey,save_file,load_file,nn,F
from tokenizers import Tokenizer
H='The identity of the person and the time of the event are important.'
def source(part):
    if part=='archive':
        loc=CACHE/'public-ask.json'
        assert sha(loc)==load(ROOT/'index-ask.json')['digest']
        return load(loc)
    if part=='learning':return [r[1] for r in load(PAIRS)]
    if part=='variation':return [r[2] for r in load(PAIRS)]
    raise ValueError(part)
class Survey:
    def __init__(self):
        from transformers import DebertaV2ForSequenceClassification
        for k,r in load(NLI/'sources.json').items():assert sha(NLI/k)==r['digest']
        self.t=Tokenizer.from_file(str(NLI/'tokenizer.json'))
        self.t.no_padding()
        self.t.no_truncation()
        self.net=DebertaV2ForSequenceClassification.from_pretrained(str(NLI),use_safetensors=True,local_files_only=True).eval()
    @torch.inference_mode()
    def process(self,items,hypothesis=H):
        pairs=self.t.encode_batch([(s,hypothesis) for s in items])
        width=max(len(p.ids) for p in pairs)
        if width>256 or not all(items):raise ValueError('unsupported length')
        x=torch.tensor([p.ids+[0]*(width-len(p.ids)) for p in pairs])
        vis=torch.arange(width)<torch.tensor([len(p.ids) for p in pairs])[:,None]
        side=torch.tensor([p.type_ids+[0]*(width-len(p.ids)) for p in pairs])
        assert all(side.sum(1)>0)
        out=self.net(input_ids=x,attention_mask=vis.long(),output_hidden_states=True)
        hidden=out.hidden_states
        v=F.normalize(.5*hidden[7]+hidden[11]+hidden[12],dim=-1)
        return v.half().clone(),vis.long()+side.long(),out.logits.float()
def encode_all(net,part):
    texts=source(part)
    order=sorted(range(len(texts)),key=lambda i:len(texts[i]))
    folder=CACHE/('inference-'+part)
    folder.mkdir(exist_ok=True,parents=True)
    tag=batchkey([texts,H,sha(NLI/'model.safetensors'),sha(Path(__file__))])
    print(part,len(order),flush=True)
    start=time.time()
    for block in range(0,len(order),384):
        chunk=order[block:block+384]
        p=folder/f'{tag[:12]}-{block}.safetensors'
        if not p.exists():
            data=[]
            for j in range(0,len(chunk),24):
                sel=chunk[j:j+24]
                data.append(net.process([texts[k] for k in sel]))
                if j==0 and block==0:print('first',data[0][0].shape,round(time.time()-start,1),flush=True)
            width=max(z[0].shape[1] for z in data)
            pack=dict(x=torch.cat([F.pad(z[0],(0,0,0,width-z[0].shape[1])) for z in data]),
                      mask=torch.cat([F.pad(z[1],(0,width-z[1].shape[1])) for z in data]),
                      logits=torch.cat([z[2] for z in data]),index=torch.tensor(chunk))
            save_file(pack,str(p.with_suffix('.partial')))
            p.with_suffix('.partial').rename(p)
        print(part,block+len(chunk),round(time.time()-start,1),flush=True)
    put(ROOT/f'context-{part}.json',dict(keys=tag,source=batchkey(texts),extractor=sha(Path(__file__)),files={p.name:sha(p) for p in folder.glob(tag[:12]+'*.safetensors')}))
if __name__=='__main__':
    assert __debug__
    reader=Survey()
    for part in sys.argv[1:]:encode_all(reader,part)
