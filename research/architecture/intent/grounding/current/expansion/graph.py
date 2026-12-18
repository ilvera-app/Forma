"""Query-local graph features. Reads only base blobs and ancestor commit metadata."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from focus import load_case,blobs,history,decl,Counter,csr_matrix,hashlib,time,psutil,json,re,np,digest
from acquire import requests
out=ROOT/'graph'
out.mkdir(exist_ok=True)
terms=re.compile(r'[A-Za-z_][A-Za-z0-9_]{2,70}')
imports=re.compile(r'(?m)^\s*(?:from |import |use |require\b|#include|export |using |include )[^\n]{1,250}')

def index(repo,records):
    started=time.perf_counter()
    keys=[row['id'] for row in records]
    hashes=set()
    stems=set()
    for key in keys:
        _,names,oids,_=load_case(key)
        hashes.update(oids)
        stems.update(p.rsplit('/',1)[-1].split('.')[0].lower() for p in names)
    hashes=sorted(hashes)
    rowid={h:j for j,h in enumerate(hashes)}
    vocab={}
    idx=[];ptr=[0];defs=[];ip=[];stats=Counter()
    for text in blobs(repo,hashes,stats):
        ids={vocab.setdefault(w,len(vocab)) for w in set(terms.findall(text))}
        idx.extend(sorted(ids));ptr.append(len(idx))
        defs.append([vocab[w] for w in set(decl.findall(text)) if w in vocab and vocab[w] in ids])
        ip.append(set(terms.findall(' '.join(imports.findall(text)).lower())) & stems)
    m=csr_matrix((np.ones(len(idx),dtype='f'),np.array(idx,dtype='i'),ptr),shape=(len(hashes),len(vocab)))
    del idx,vocab
    postings=m.tocsc()
    counts=np.diff(m.indptr)
    defptr=np.cumsum([0]+[len(v) for v in defs])
    ds=csr_matrix((np.ones(defptr[-1],dtype='f'),np.array([j for v in defs for j in v],dtype='i'),defptr),shape=m.shape).tocsc()
    seen=set()
    examples=[];commits=[];values=[];labels=[]
    rng=np.random.default_rng(4417)
    for r in records:
        x,names,oids,sha=load_case(r['id'])
        assert sha==r['commit']
        paths={s:i for i,s in enumerate(names)}
        n=len(names)
        ids=np.array([rowid[h] for h in oids])
        prefixes=[p.rpartition('/')[0] for p in names]
        suffixes=[p.rsplit('.',1)[-1] for p in names]
        bases=[p.rsplit('/',1)[-1].split('.')[0].lower() for p in names]
        tokens=[set(terms.findall(w.replace('_',' '))) for w in bases]
        files_by_commit=[]
        recent=history(repo,sha)
        for age,(h,parents,title,changed) in enumerate(recent):
            members=sorted({paths[p] for p in changed if p in paths})
            files_by_commit.append((age,h,len(changed),members))
        def metrics(a):
            ar=ids[a]
            cols=m.indices[m.indptr[ar]:m.indptr[ar+1]]
            z=postings[:,cols].tocsr()[ids].tocoo()
            weight=np.log((n+1)/(np.bincount(z.col,minlength=len(cols))+.5))
            def group(w):return np.bincount(z.row,weights=w,minlength=n)
            overlap=group(np.ones(len(z.row)))
            rarity=group(weight[z.col])
            rarest=np.zeros(n)
            np.maximum.at(rarest,z.row,weight[z.col])
            referenced=ds[:,cols].tocsr()[ids].tocoo()
            forward=np.bincount(referenced.row,weights=weight[referenced.col],minlength=n)
            target=set(defs[ar])
            have=np.array([w in target for w in cols],dtype=bool)
            reverse=group((weight*have)[z.col])
            word_count=counts[ids]
            relative=np.sqrt((1.+counts[ar])*(1.+word_count))
            shared=overlap/relative
            ratio=overlap/(1+np.minimum(counts[ar],word_count))
            co=np.zeros((n,3))
            for age,h,k,group_ids in files_by_commit:
                if a in group_ids:
                    co[group_ids,0]+=1
                    co[group_ids,1]+=1/(age+1)
                    co[group_ids,2]+=1/k
            # Co-edit is a separate baseline. Never feed an event as a predictor of itself.
            feats=np.column_stack([shared,ratio,rarity/relative,rarest,forward,reverse,
                np.log1p(word_count),np.log1p(overlap),np.abs(np.log((word_count+1)/(counts[ar]+1))),
                [p==prefixes[a] for p in prefixes],[p==suffixes[a] for p in suffixes],
                [p==bases[a] for p in bases],[len(t&tokens[a]) for t in tokens],
                [p in ip[ar] for p in bases],[bases[a] in ip[b] for b in ids],
                [len(ip[b]&ip[ar]) for b in ids],
                [int('/test' in '/'+p.lower() or 'spec' in v) for p,v in zip(names,bases)]])
            feats[a,:]=0
            return feats.astype('f'),co.astype('f')
        a=r['ranks']['passage'][0]
        feat,prior=metrics(a)
        assert np.isfinite(feat).all()
        np.savez_compressed(out/(r['id']+'.npz'),features=feat,prior=prior,anchor=a,commit=sha)
        if repo in python_repos:
            picked=0
            for age,h,k,group_ids in files_by_commit:
                if h in seen or len(group_ids)<2 or k>12:continue
                seen.add(h)
                source=int(rng.choice(group_ids))
                f,_=metrics(source)
                hard=np.concatenate([np.argsort(-f[:,j],kind='stable')[:8] for j in [0,2,4,5,9,13,14]])
                keep=np.setdiff1d(np.unique(np.r_[group_ids,hard,rng.choice(n,min(24,n),replace=False)]),[source])
                y=np.isin(keep,group_ids)
                if not y.any() or y.all():continue
                examples.append(len(keep));labels.extend(y);values.append(f[keep])
                commits.append(h);picked+=1
                if picked==2:break
    path=out/repo.replace('/','__')
    if values:
        np.savez_compressed(str(path)+'.train.npz',features=np.vstack(values),labels=labels,lengths=examples,commits=commits)
    info=dict(repo=repo,cases=len(records),events=len(commits),blobs=len(hashes),bytes=stats['bytes'],
        seconds=round(time.perf_counter()-started,2),peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,2))
    Path(str(path)+'.json').write_text(json.dumps(info))
    print(repo,len(records),len(commits),info['seconds'],flush=True)

def rows():
    assert digest((ROOT.parent/'focus-predictions.json').read_bytes())==json.loads((ROOT.parent/'focus-lock.json').read_text())['sha']
    return json.loads((ROOT.parent/'focus-predictions.json').read_text())
if __name__=='__main__':
    records=rows()
    python_repos={r[0] for r in requests()}
    for repo in sorted(set(r['project'] for r in records)):
        if len(sys.argv)>1 and repo not in sys.argv[1:]:continue
        index(repo,[r for r in records if r['project']==repo])
