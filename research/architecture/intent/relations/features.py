"""Frozen encoder. Only raw words are encoded. Training annotations stay outside the tensors."""
import os,re,hashlib,time
from pathlib import Path
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import torch,numpy as np
from transformers import AutoModel,AutoTokenizer
D=Path(__file__).parent
torch.set_num_threads(4)
def words(s):
    return re.findall(r"[\w]+(?:-[\w]+)*|[^\w\s]",s.replace('’',"'").casefold())
def unmark(s):
    ws=[]; anchors=[]
    for segment in re.split(r'(<[^>]+>)',s):
        if segment.startswith('<'):
            anchors.append(len(ws))
            segment=segment[1:-1]
        ws.extend(words(segment))
    return ws,anchors

class Encoder:
    def __init__(self):
        folder=D/'encoder'
        for line in (folder/'hashes.txt').read_text().splitlines():
            name,digest,_=line.split()
            assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==digest
        self.t=AutoTokenizer.from_pretrained(folder,local_files_only=True)
        self.m=AutoModel.from_pretrained(folder,use_safetensors=True,local_files_only=True).eval()
        self.noise=torch.randn((len(self.t),384),generator=torch.Generator().manual_seed(4407))
    @torch.inference_mode()
    def embed(self,seqs):
        out=[None]*len(seqs)
        order=sorted(range(len(seqs)),key=lambda i:len(seqs[i]))
        for a in range(0,len(order),64):
            batch=order[a:a+64]
            texts=[seqs[i] for i in batch]
            t=self.t(texts,is_split_into_words=True,padding=True,return_tensors='pt')
            if t.input_ids.size(1)>256:raise ValueError('input too long for this experiment')
            h=self.m(**t,output_hidden_states=True).hidden_states
            both=torch.stack([self.noise[t.input_ids],(h[4]+h[6])/2],2)
            for j,i in enumerate(batch):
                ids=torch.tensor([k if k is not None else len(seqs[i]) for k in t.word_ids(j)])
                vec=torch.zeros((len(seqs[i])+1,2,384))
                vec.index_add_(0,ids,both[j])
                out[i]=torch.nn.functional.normalize(vec[:-1],dim=-1).half().clone()
            if a and a%1600==0:print('encoded',a,flush=True)
        return out

if __name__=='__main__':
    from generate import training
    t=time.perf_counter()
    examples=training()
    inputs=[unmark(ex[2])[0] for ex in examples]
    embeddings=Encoder().embed(inputs)
    torch.save(dict(features=embeddings,key=hashlib.sha256(repr(inputs).encode()).hexdigest()),D/'train-cache.pt')
    print('cache seconds',time.perf_counter()-t)
