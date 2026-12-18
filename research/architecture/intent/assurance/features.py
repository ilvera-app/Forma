"""Shared lightweight encoder and training-only minibatches for the pinned local weights."""
from pathlib import Path
import sys,hashlib,json
D=Path(__file__).resolve().parent
I=D.parent
C=I/'closure'
R=I/'repair'
sys.path.insert(0,str(C))
from compact import Encoder,words,torch,F,nn,unmark,tensorize,LABEL,Pool,batch
torch.set_num_threads(3)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

@torch.inference_mode()
def minibatch(encoder,items):
    """Replicate the compact reader, masking padding and pooling subtokens by word id."""
    result=[None]*len(items)
    w=encoder.w
    ordered=sorted(range(len(items)),key=lambda i:len(items[i]))
    for off in range(0,len(items),48):
        ix=ordered[off:off+48]
        parsed=[encoder.t.encode(items[i],is_pretokenized=True) for i in ix]
        n=max(len(t.ids) for t in parsed)
        assert n<=256
        ids=torch.tensor([p.ids+[0]*(n-len(p.ids)) for p in parsed])
        mask=(torch.arange(n)[None,:]<torch.tensor([len(p.ids) for p in parsed])[:,None])[:,None,None,:]
        def norm(x,k):return F.layer_norm(x,(384,),w[k+'.weight'],w[k+'.bias'],1e-12)
        def dense(x,k):return F.linear(x,w[k+'.weight'],w[k+'.bias'])
        x=w['embeddings.word_embeddings.weight'][ids]+w['embeddings.token_type_embeddings.weight'][0]
        x=norm(x+w['embeddings.position_embeddings.weight'][:n],'embeddings.LayerNorm')
        for layer in range(6):
            pre='encoder.layer.'+str(layer)+'.'
            q,k,v=[dense(x,pre+'attention.self.'+name).reshape(len(ix),n,12,32).transpose(1,2)
                   for name in ('query','key','value')]
            att=F.scaled_dot_product_attention(q,k,v,attn_mask=mask).transpose(1,2).reshape(len(ix),n,384)
            x=norm(x+dense(att,pre+'attention.output.dense'),pre+'attention.output.LayerNorm')
            hidden=F.gelu(dense(x,pre+'intermediate.dense'))
            x=norm(x+dense(hidden,pre+'output.dense'),pre+'output.LayerNorm')
            if layer==3:mid=x
        feats=torch.stack((encoder.noise[ids],(x+mid)/2),2)
        for j,i in enumerate(ix):
            size=len(items[i])
            idmap=torch.tensor([size if k is None else k for k in parsed[j].word_ids])
            pooled=torch.zeros(size+1,2,384)
            pooled.index_add_(0,idmap,feats[j,:len(idmap)])
            result[i]=F.normalize(pooled[:-1],dim=-1).half().clone()
    return result

def embed(items):
    enc=Encoder()
    vectors=minibatch(enc,items)
    delta=max(float((vectors[i]-enc.embed([items[i]])[0]).abs().max()) for i in range(0,len(items),113))
    print('training vectors',len(items),'max sampled batch discrepancy',delta,flush=True)
    assert delta<.001
    return vectors
