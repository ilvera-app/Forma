"""One shared contextual encoder across target identities. Only the states cross turns."""
import torch, numpy as np
from torch import nn
from torch.nn import functional as F
from interface import WIDTHS,tokens
from sklearn.feature_extraction.text import HashingVectorizer
torch.set_num_threads(3)
chars=HashingVectorizer(analyzer='char_wb',ngram_range=(2,4),n_features=512,lowercase=False)
def prepare(examples):
    return [(tokens(names,focus,turn,i),prev[i],end[i]) for names,focus,turn,prev,end in examples for i in range(len(names))]

def arrays(rows,vocab):
    unknown={word for words,_,_ in rows for word in words if word not in vocab}
    ext={**vocab,**{v:len(vocab)+i for i,v in enumerate(sorted(unknown))}}
    x=torch.zeros((len(rows),max(len(r[0]) for r in rows)),dtype=torch.long)
    for i,(words,_,_) in enumerate(rows):
        x[i,:len(words)]=torch.tensor([ext[w] for w in words])
    matrix=torch.tensor(chars.transform(list(ext)).toarray(),dtype=torch.float32)
    matrix[0]=0
    return x,torch.tensor([p for _,p,_ in rows]),torch.tensor([y for _,_,y in rows]),matrix

class Model(nn.Module):
    def __init__(self,count):
        super().__init__()
        self.lookup=nn.Embedding(count,40,padding_idx=0)
        self.subword=nn.Linear(512,40,bias=False)
        self.convs=nn.ModuleList([nn.Conv1d(40,64,5,padding=2),nn.Conv1d(64,64,5,padding=2),
                                  nn.Conv1d(64,64,5,padding=2),nn.Conv1d(64,64,5,padding=2)])
        self.focus=nn.Linear(40,64)
        self.attn=nn.Conv1d(64,5,1)
        self.heads=nn.ModuleList([nn.Sequential(nn.Linear(64+w,48),nn.GELU(),nn.Linear(48,w+1)) for w in WIDTHS])
    def forward(self,x,prev,chars):
        mask=(x!=0).unsqueeze(1)
        # Project only the distinct words present in this batch.
        u,idx=x.unique(return_inverse=True)
        words=self.lookup(torch.where(u<self.lookup.num_embeddings,u,torch.ones_like(u)))
        words=F.dropout(words,p=.15,training=self.training)+self.subword(chars[u])*3
        z=words[idx].transpose(1,2)
        focus=self.focus(z[:,:,0]).unsqueeze(2)
        for j,conv in enumerate(self.convs):
            z=F.gelu(conv(z)+(focus if j==0 else z))*mask
        attn=self.attn(z).masked_fill(~mask,-1e6).softmax(-1)
        features=attn@z.transpose(1,2)
        probabilities=[]
        for j,w in enumerate(WIDTHS):
            last=F.one_hot(prev[:,j],w).float()
            raw=self.heads[j](torch.cat([features[:,j],last],-1)).softmax(-1)
            probabilities.append(raw[:,:w]+raw[:,w:]*last)
        return probabilities,features

def train(examples,epochs=10):
    torch.manual_seed(4041)
    rows=prepare(examples)
    vocab={word:i for i,word in enumerate(['<pad>','<unk>']+sorted(set(w for r,_,_ in rows for w in r)))}
    model=Model(len(vocab))
    opt=torch.optim.AdamW(model.parameters(),lr=.003)
    x,p,y,c=arrays(rows,vocab)
    for epoch in range(epochs):
        correct=0
        for ids in torch.randperm(len(x)).split(128):
            v=x[ids]
            v=v[:,:int((v>0).sum(1).max())]
            pred,_=model(v,p[ids],c)
            # Supervision is the final state. No alignment or operation is given.
            loss=sum(F.nll_loss(a.clamp_min(1e-10).log(),y[ids,j]) for j,a in enumerate(pred))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),3.)
            opt.step()
            correct+=int((torch.stack([a.argmax(-1) for a in pred],1)==y[ids]).all(1).sum())
        if epoch in [0,4,9]:print(len(examples),epoch+1,round(correct/len(rows),4),flush=True)
    return model.eval(),vocab

@torch.no_grad()
def predict(net,examples):
    model,vocab=net
    x,p,_,c=arrays(prepare(examples),vocab)
    scores=[];features=[]
    for i in range(0,len(x),128):
        soft,h=model(x[i:i+128],p[i:i+128],c)
        scores.append(torch.cat(soft,1))
        features.append(h)
    scores=torch.cat(scores)
    hard=torch.stack([s.argmax(1) for s in scores.split(WIDTHS,1)],1)
    return hard.numpy().reshape(len(examples),-1,5),scores.numpy(),torch.cat(features).numpy()
