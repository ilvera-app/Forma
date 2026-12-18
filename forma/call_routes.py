"""Masked call retrieval. Index routes are distinct from the learned shortlist ranker."""
import math,heapq,time
from collections import Counter,defaultdict
import numpy as np


class Routes:
    def __init__(self,docs,events,mode):
        self.mode=mode
        self.n=len(docs)
        self.tokens=[frozenset(d["tokens"]) for d in docs]
        self.params=[frozenset(d["params"]) for d in docs]
        self.arity=[d["length"]for d in docs]
        self.freq=Counter()
        self.graph=defaultdict(Counter)
        self.aliases=defaultdict(Counter)
        raw=defaultdict(dict)
        for i,d in enumerate(docs):
            for w in d["tokens"]:raw[0,w][i]=1
            for w in d["params"]:raw[1,w][i]=1
            if mode!="no_links":
                for j in d["links"]:
                    self.graph[i][j]+=1
                    self.graph[j][i]+=1
        self.idf={w:math.log((self.n+1)/(1+len(b)))for (k,w),b in raw.items()if k==0}
        for e in events:
            i=e["target"]
            self.freq[i]+=1
            q=e["q"]
            for w in q["tokens"]:self.aliases[i][w]+=1
            if mode!="no_links":
                for j in q["peers"]:
                    self.graph[i][j]+=5
                    self.graph[j][i]+=5
        for i,words in self.aliases.items():
            for w,n in words.items():raw[2,w][i]=n
        self.direct={i:dict(v.most_common(24))for i,v in self.graph.items()}
        for i,v in self.graph.items():raw[3,i]=v
        # Infer weaker links through common neighbors. Discount ubiquitous hubs.
        self.bridge={}
        if mode!="no_links":
            for i,adj in self.direct.items():
                neighbors=Counter()
                for j in adj:
                    for k in self.direct[j]:
                        if i!=k and k not in adj:neighbors[k]+=1/math.sqrt(len(self.graph[j]))
                if neighbors:
                    self.bridge[i]=dict(neighbors.most_common(12))
                    raw[4,i]=self.bridge[i]
        self.graph.clear()
        self.post={}
        self.total=self.kept=0
        self.fanout={}
        for (kind,w),b in raw.items():
            n=len(b)
            self.fanout[kind,w]=n
            strength=math.log((self.n+1)/(n+1))**1.5
            def entry(i,v):
                if kind==0:return strength/(1+.012*len(self.tokens[i]))
                if kind==1:return strength*1.6
                if kind==2:return strength*math.log(1+v)/math.sqrt(self.freq[i])
                if kind==3:return strength*(3+math.log1p(v))
                return strength*.85*v
            entries=[(i,entry(i,v))for i,v in b.items()]
            self.total+=n
            if mode=="full":
                self.post[kind,w]=(np.array([i for i,v in entries],dtype=np.int32),
                                   np.array([v for i,v in entries]))
                self.kept+=n
            else:
                if mode=="arbitrary":retained=entries[:24]
                else:
                    def priority(pair):
                        i,v=pair
                        return v*(1+math.log1p(self.freq[i]))/(1+.004*len(self.tokens[i]))
                    retained=heapq.nlargest(24,entries,key=priority)
                self.kept+=len(retained)
                self.post[kind,w]=retained

    def shortlist(self,q):
        keys=[]
        local=set(q["local"])
        for w in q["tokens"]:
            for kind in (0,2):keys.append(((kind,w),1.8 if w in local else 1.))
        for w in q["keywords"]:keys.append(((1,w),2.))
        for i in q["peers"]:
            keys.extend([((3,i),4.),((4,i),1.5)])
        keys=[(k,v)for k,v in keys if k in self.post]
        visits=0
        if self.mode=="full":
            scores=np.zeros(self.n)
            for k,v in keys:
                ids,weights=self.post[k]
                scores[ids]+=weights*v
                visits+=len(ids)
            top=np.argpartition(-scores,47)[:48]
            ids=[(int(i),float(scores[i]))for i in top if scores[i]>0]
            ids.sort(key=lambda t:(-t[1],t[0]))
            return ids,self.n,visits
        keys.sort(key=lambda z:self.fanout[z[0]]/(z[1]**2))
        scores={}
        for k,v in keys[:24]:
            for i,w in self.post[k]:
                scores[i]=scores.get(i,0.)+w*v
                visits+=1
        return heapq.nlargest(48,scores.items(),key=lambda z:z[1]),len(scores),visits

    def features(self,q,ids):
        words=set(q["tokens"])
        local=set(q["local"])
        kwargs=set(q["keywords"])
        peers=q["peers"] if self.mode!="no_links" else ()
        out=[]
        for i,score in ids:
            common=self.tokens[i]&words
            weights=[self.idf.get(w,0.)for w in common]
            called=self.aliases.get(i,{})
            seen=[called[w] for w in words if w in called]
            direct=[self.direct.get(j,{}).get(i,0)for j in peers]
            bridge=[self.bridge.get(j,{}).get(i,0.) for j in peers]
            out.append((len(self.tokens[i]),len(words),len(common),sum(weights),max(weights,default=0),
                len(common)/(1+len(self.tokens[i])),len(common)/(1+len(words)),len(common&local),
                len(kwargs),len(kwargs&self.params[i]),len(kwargs-self.params[i]),len(self.params[i]),
                self.arity[i]-q["arity"],self.freq[i],len(seen),sum(seen),max(seen,default=0),
                sum(seen)/(1+self.freq[i]),len(peers),max(direct,default=0),sum(direct),
                max(bridge,default=0),sum(bridge),len(self.direct.get(i,{})),score))
        return out
