"""Index immutable trees. Never import or execute a candidate repository."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='2'
from cohorts import *
from data import sanitize
import numpy as np
from collections import Counter
import tempfile,psutil
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import HashingVectorizer

cache=D/'indexes'
cache.mkdir(exist_ok=True)
word=re.compile(r'[a-zA-Z_][a-zA-Z_0-9]{1,100}')
decl=re.compile(r'\b(?:class|def|fn|func|function|trait|enum|interface|struct|module|namespace|type)\s+([A-Za-z_][A-Za-z0-9_]*)')
parts=re.compile(r'[A-Z]+(?=[A-Z][a-z]|[^a-zA-Z]|$)|[A-Z]?[a-z]+|[0-9]+')
def terms(s):
    # Raw terms preserve exact identifiers. Parts allow language/code overlap.
    counts=Counter(word.findall(s))
    out=Counter()
    for token,count in counts.items():
        low=token.lower()
        out[low]+=count
        if '_' in token or not token.islower():
            for t in parts.findall(token):
                if len(t)>1 and t.lower()!=low:out[t.lower()]+=count
    return out

def snapshot(repo,commit):
    raw=git(repo,'ls-tree','-rz','--full-tree',commit)
    items={}
    for line in raw.split(b'\0'):
        if not line:continue
        info,name=line.split(b'\t',1)
        mode,kind,sha=info.split()
        if kind==b'blob' and mode in (b'100644',b'100755'):
            items[name.decode('utf-8','surrogateescape')]=sha.decode()
    assert items
    return items

def history(repo,commit):
    raw=git(repo,'log','--first-parent','--diff-merges=first-parent','--no-renames',
            '-n','32','--format=%x1e%H%x00%P%x00%s%x00','--name-only','-z',commit)
    chain=[]
    for block in raw.split(b'\x1e')[1:]:
        sha,parents,title,paths=block.split(b'\x00',3)
        chain.append((sha.decode(),parents.decode().split(),title.decode('utf8','replace'),
                   [p.decode('utf8','surrogateescape') for p in paths.lstrip(b'\x00\n').split(b'\x00') if p]))
    assert chain[0][0]==commit
    assert all(x[1][0]==y[0] for x,y in zip(chain,chain[1:]))
    return chain[:-1]

def blobs(repo,hashes,stats):
    with tempfile.TemporaryFile() as batch:
        batch.write(('\n'.join(hashes)+'\n').encode());batch.seek(0)
        with subprocess.Popen(['git','-C',directory(repo),'cat-file','--batch'],stdin=batch,stdout=subprocess.PIPE) as proc:
            for oid in hashes:
                sha,kind,n=proc.stdout.readline().split()
                assert sha.decode()==oid and kind==b'blob'
                data=proc.stdout.read(int(n))
                assert proc.stdout.read(1)==b'\n'
                assert hashlib.sha1(kind+b' '+n+b'\0'+data).hexdigest()==oid
                stats['bytes']+=len(data)
                if len(data)>524288 or b'\x00' in data:
                    stats['path_only']+=1
                    yield ''
                else:yield data.decode('utf8','replace')
            assert proc.wait()==0

def sparse(entries,vocab):
    counts=[];indices=[];indptr=[0];length=[]
    for freq in entries:
        length.append(sum(freq.values()))
        for s,n in freq.items():
            if s in vocab:
                indices.append(vocab[s]);counts.append(n)
        indptr.append(len(counts))
    return (csr_matrix((np.array(counts,dtype='f'),indices,indptr),shape=(len(length),len(vocab))).tocsc(),
            np.array(length,dtype='f'))

def scores(index,ids,query):
    m,length=index
    lens=length[ids]
    values=m[:,list(query)].tocsr()[ids].tocoo()
    r,c,f=values.row,values.col,values.data
    n=len(ids)
    idf=np.log((n+1)/(np.bincount(c,minlength=len(query))+.5))
    q=np.log1p(list(query.values()))
    term=idf[c]*q[c]
    bm=f*2.5/(f+1.5*(.25+.75*lens[r]/max(1,lens.mean())))
    def agg(v):return np.bincount(r,weights=v,minlength=n)
    maximum=np.zeros(n)
    np.maximum.at(maximum,r,term)
    return [agg(term*bm),agg(term),agg(term**2),maximum,agg(term*np.log1p(f)),np.log1p(lens)]

def process(repo,rows,prior):
    started=time.perf_counter()
    stats=Counter()
    trees={};hist={}
    for _,ident,c,_,_ in rows:
        if c not in trees:
            trees[c]=snapshot(repo,c)
            hist[c]=history(repo,c)
    hashes=sorted({v for t in trees.values() for v in t.values()})
    paths=sorted({p for t in trees.values() for p in t})
    hids={v:i for i,v in enumerate(hashes)};pids={v:i for i,v in enumerate(paths)}
    queries=[terms(sanitize(r[3])) for r in rows]
    vocab={w:i for i,w in enumerate(sorted(set().union(*queries)))}
    # Pool only storage. Every document frequency is calculated on this request's tree.
    defs=[]
    def stream():
        for text in blobs(repo,hashes,stats):
            defs.append(terms(' '.join(decl.findall(text))))
            yield terms(text)
    code=sparse(stream(),vocab)
    names=sparse(defs,vocab); del defs
    file_index=sparse((terms(s) for s in paths),vocab)
    stem_index=sparse((terms(s.rsplit('/',1)[-1].split('.')[0]) for s in paths),vocab)
    vector=HashingVectorizer(n_features=2**16,alternate_sign=False,ngram_range=(1,2))
    suffix=Counter(s.rpartition('.')[2] for s in paths)
    records=[]
    for row,q in zip(rows,queries):
        _,ident,c,statement,_=row
        tree=trees[c]
        files=sorted(tree)
        pi=[pids[p] for p in files];bi=[hids[tree[p]] for p in files]
        mapped={vocab[k]:n for k,n in q.items()}
        text=sanitize(statement)
        lower=text.lower().replace('\\','/')
        filename=[float(s.lower() in lower) for s in files]
        basename=[float(s.rsplit('/',1)[-1].lower() in lower) for s in files]
        # File class and extension are generic metadata. No repository-specific paths.
        pathfeatures=scores(file_index,pi,mapped)+scores(stem_index,pi,mapped)+[
            filename,basename,[p.count('/') for p in files],
            [int(bool(re.search(r'(^|[/_.-])(tests?|specs?)([/_.-]|$)',p.lower()))) for p in files],
            [int(p.endswith(('.md','.rst','.txt'))) for p in files]]
        core=scores(code,bi,mapped)+scores(names,bi,mapped)
        positions={p:i for i,p in enumerate(files)}
        recent=np.zeros((len(files),5),dtype='f')
        if hist[c]:
            sim=(vector.transform([sanitize(x[2]) for x in hist[c]])@vector.transform([text]).T).toarray().ravel()
            for age,(_,_,_,touched) in enumerate(hist[c]):
                ix=[positions[f] for f in touched if f in positions]
                if not ix:continue
                recent[ix,0]+=1
                recent[ix,1]+=1/(age+1)
                recent[ix,2]+=1/len(touched)
                recent[ix,3]+=sim[age]
                recent[ix,4]=np.maximum(recent[ix,4],sim[age])
        older=np.zeros((len(files),3),dtype='f')
        if ident in prior:
            for j,k in enumerate(['language','code','linked']):
                for rank,p in enumerate(prior[ident][k]):
                    if p in positions:older[positions[p],j]=1/(1+rank)
        features=np.column_stack(pathfeatures+core+[recent,older]).astype('f')
        assert features.shape==(len(files),37) and np.isfinite(features).all()
        dest=cache/(ident+'.npz')
        np.savez_compressed(dest,features=features,paths=np.array(files),oids=np.array([tree[p] for p in files]),base=c)
        records.append(dict(repo=repo,id=ident,commit=c,n=len(files),ancestors=[x[0] for x in hist[c]],
                    source=digest(statement.encode()),index=digest(dest.read_bytes())))
    info=dict(repo=repo,records=records,blobs=len(hashes),**stats,seconds=round(time.perf_counter()-started,2),
              peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,2))
    (cache/(repo.replace('/','__')+'.json')).write_text(json.dumps(info))
    print(repo,len(rows),len(hashes),info['seconds'],info['peak_mib'],flush=True)

def digest(b):return hashlib.sha256(b).hexdigest()
if __name__=='__main__':
    rows=fresh()+requests()
    prior={r['id']:r['predictions'] for r in json.loads((D.parent/'forward-predictions.json').read_text())}
    # One worker per repository invocation. Cache files can be resumed.
    for repo in sorted(set(r[0] for r in rows)):
        if len(sys.argv)>1 and repo not in sys.argv[1:]:continue
        process(repo,[r for r in rows if r[0]==repo],prior)
