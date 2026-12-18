"""Single-example encoder for the pinned local MiniLM weights. No training runtime."""
from kernel import *
import hashlib
from pathlib import Path
from tokenizers import Tokenizer
from safetensors.torch import load_file
LABEL=['personal','shared','timed','clarify']
batch=encode

class Encoder:
    def __init__(self):
        folder=Path(__file__).resolve().parents[1]/'relations/encoder'
        for line in (folder/'hashes.txt').read_text().splitlines():
            filename,expected,_=line.split()
            with (folder/filename).open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=expected:raise ValueError('changed encoder')
        self.t=Tokenizer.from_file(str(folder/'tokenizer.json'))
        self.t.no_padding()
        self.t.no_truncation()
        self.w=load_file(str(folder/'model.safetensors'),device='cpu')
        self.noise=torch.randn((self.t.get_vocab_size(),384),generator=torch.Generator().manual_seed(4407))
    @torch.inference_mode()
    def embed(self,seqs):
        if len(seqs)!=1 or not seqs[0]:raise ValueError('one nonempty request required')
        encoded=self.t.encode(seqs[0],is_pretokenized=True)
        n=len(encoded.ids)
        if n>256:raise ValueError('overlength request')
        ids=torch.tensor(encoded.ids)
        w=self.w
        def ln(x,k):return F.layer_norm(x,(384,),w[k+'.weight'],w[k+'.bias'],1e-12)
        def dense(x,k):return F.linear(x,w[k+'.weight'],w[k+'.bias'])
        x=w['embeddings.word_embeddings.weight'][ids]+w['embeddings.token_type_embeddings.weight'][0]
        x=ln(x+w['embeddings.position_embeddings.weight'][:n],'embeddings.LayerNorm')
        for layer in range(6):
            pre='encoder.layer.'+str(layer)+'.'
            q,k,v=[dense(x,pre+'attention.self.'+name).reshape(1,n,12,32).transpose(1,2)
                   for name in ('query','key','value')]
            att=F.scaled_dot_product_attention(q,k,v).transpose(1,2).reshape(n,384)
            x=ln(x+dense(att,pre+'attention.output.dense'),pre+'attention.output.LayerNorm')
            hidden=F.gelu(dense(x,pre+'intermediate.dense'))
            x=ln(x+dense(hidden,pre+'output.dense'),pre+'output.LayerNorm')
            if layer==3:mid=x
        features=torch.stack((self.noise[ids],(mid+x)/2),1)
        size=len(seqs[0])
        indices=torch.tensor([size if i is None else i for i in encoded.word_ids])
        vec=torch.zeros((size+1,2,384))
        vec.index_add_(0,indices,features)
        return [F.normalize(vec[:-1],dim=-1).half().clone()]
