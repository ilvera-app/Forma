"""Static code measurements. Do not execute source snippets or read any outputs of generators."""
import sys,os,re,unicodedata,math,itertools
from pathlib import Path
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
RAW=D/'raw'
sys.path.insert(0,str(D.parent))
from releases import sha,load,put,hashbytes
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from scipy import sparse
TOKEN=re.compile(r'''(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|[a-zA-Z_$]\w*|[0-9]+(?:\.[0-9]+)?|<=|>=|==|!=|&&|\|\||->|=>|[^\s])''')
def canon(token):
    if token[0].isalpha()or token[0]in '_$':return 'W'
    if token[0].isdigit():return 'D'
    if token[0]in '\'"':return 'S'
    return token
def signature(code):
    stream=TOKEN.findall(code)
    return ' '.join(s.casefold() for s in stream),' '.join(canon(s) for s in stream)
def cluster(streams):
    # Connect word-for-word identity, identical structure and near-identical runs of five tokens.
    parents=list(range(len(streams)))
    def root(i):
        while parents[i]!=i:i=parents[i]
        return i
    exact=Counter()
    left=[];right=[];cols={}
    for i,(plain,without)in enumerate(streams):
        ids=without.split()
        grams={' '.join(ids[j:j+5])for j in range(len(ids)-4)}
        for part in grams:
            left.append(i);right.append(cols.setdefault(part,len(cols)))
    a=sparse.csr_matrix((np.ones(len(left)),(left,right)),shape=(len(streams),len(cols)))
    common=(a@a.T).toarray()
    size=common.diagonal()
    for i,j in itertools.combinations(range(len(streams)),2):
        tag=None
        if streams[i][0]==streams[j][0]:tag='equal'
        elif streams[i][1]==streams[j][1]:tag='structure'
        elif min(size[i],size[j])>=8 and common[i,j]>=.82*(size[i]+size[j]-common[i,j]):tag='near'
        if tag:
            exact[tag]+=1
            r,t=root(i),root(j)
            parents[max(r,t)]=min(r,t)
    return list(map(root,range(len(streams)))),dict(exact)

def stats(x):
    a=np.asarray(x if len(x)else [0.],float)
    return [a.mean(),a.std(),a.max(),a.min(),*np.quantile(a,[.25,.5,.75]),np.mean(a==0)]
def features(code):
    lines=code.splitlines()or ['']
    non=[s for s in lines if s.strip()]or ['']
    words=TOKEN.findall(code)
    ids=[k for k in words if canon(k)=='W']
    size=max(1,len(code));n=max(1,len(words));m=len(non)
    widths=[len(s.expandtabs(4))for s in non]
    indent=[len(s.expandtabs(4))-len(s.expandtabs(4).lstrip())for s in non]
    base=[size,n,m,len(lines),len(ids),len(set(ids)),sum(s.isspace()for s in code)/size,
          sum(canon(k)not in ('W','D','S')for k in words)/n,np.std(indent),np.std(widths)]
    punctuation=['.','/',',','?',':',';','!','*','%','+','-','=','#','&','[',']','(',')','{','}','<','>','|','_','@']
    format_features=stats(widths)+stats(indent)+stats(np.abs(np.diff(indent)))+stats(np.abs(np.diff(widths)))
    for pattern in [r'\t',r'\S',r'\w',r' {2,}',r'\s$',r'\(|\)',r'\w\.\w',r' +[=+-] +',r'".*?"',r'^ *(?://|#|\*)',r'^ *$',r'[A-Z]']:
        format_features.extend(stats([len(re.findall(pattern,s))for s in lines]))
    format_features.extend([len({x for x in indent})/m,len({x for x in widths})/m])
    for step in (2,3,4,8):
        format_features.append(sum(x%step==0 for x in indent)/m)
    structure=[]
    for p in punctuation:
        values=[s.count(p)for s in non]
        structure.extend([sum(values)/m,max(values),sum(v>0 for v in values)/m,code.count(p)/size])
    for start,end in [('(',')'),('[',']'),('{','}')]:
        balance=0;depth=[]
        for w in words:
            if w==start:balance+=1
            if w==end:balance-=1
            depth.append(balance)
        structure.extend(stats(depth))
    for k in (1,2,3):
        kinds=[' '.join(canon(t)for t in words[i:i+k])for i in range(len(words)-k+1)]
        frequency=Counter(kinds)
        structure.extend([len(frequency)/n,max(frequency.values(),default=0)/n])
    semantics=stats([len(s)for s in ids])+stats(list(Counter(ids).values()))
    semantics.extend(stats([len(re.findall(r'[A-Z]?[a-z]+|[0-9]+|[A-Z]+',s)) for s in ids]))
    for p in [r'_',r'[a-z][A-Z]',r'^[A-Z]',r'^[a-z]+$',r'\d',r'^.$',r'^.{1,2}$',r'^.{12,}$']:
        semantics.append(sum(re.search(p,s)is not None for s in ids)/max(len(ids),1))
    first={}
    uses=[]
    for i,s in enumerate(words):
        if canon(s)!='W':continue
        if s in first:uses.append(i-first[s])
        first[s]=i
    semantics.extend(stats(uses))
    semantics.extend(stats([len(TOKEN.findall(s))for s in non]))
    return dict(base=base,layout=format_features,operators=structure,names=semantics)

def run():
    assert __debug__
    src=load(D/'source.json')
    assert src['protocol']==sha(D/'protocol.md')
    signals=defaultdict(list)
    meta=[];targets=[];forms=[]
    for k,v in sorted(src['files'].items()):
        path=RAW/k
        assert sha(path)==v['digest']
        source,language,kind=path.stem.split('_')
        for r in load(path):
            code=unicodedata.normalize('NFKC',r['code_snippet']).replace('\r\n','\n')
            forms.append(signature(code))
            for feature,row in features(code).items():signals[feature].append(row)
            public=dict(cohort=source,setting=language+'-'+kind,study=[r['LOC'],r['cyclomatic_complexity']])
            meta.append(public)
            targets.append(r['mean_score'])
    groups,pairs=cluster(forms)
    test={k for k,row in zip(groups,meta)if row['cohort']=='Dorn'}
    dev={k for k,row in zip(groups,meta)if row['cohort']=='Buse'}
    selected=defaultdict(list)
    for i,(k,row)in enumerate(zip(groups,meta)):
        r=row['cohort']
        row['family']=k
        part='test'if r=='Dorn'else 'excluded' if k in test or (k in dev and r!='Buse') else 'dev' if r=='Buse'else 'fit'
        row['part']=part
        selected[part].append(i)
    put(RAW/'controls.json',meta)
    info={}
    for part,ids in selected.items():
        target_file=RAW/(part+'-ratings.json')
        put(target_file,[targets[i]for i in ids])
        info[part]=dict(count=len(ids),sha=sha(target_file),groups=len({groups[i]for i in ids}),
                        settings=Counter(meta[j]['setting']for j in ids))
    matrices={}
    for k,x in signals.items():
        a=np.array(x,float)
        assert np.isfinite(a).all()
        file=RAW/(k+'.npy')
        if file.exists():assert np.array_equal(np.load(file,allow_pickle=False),a)
        else:np.save(file,a,allow_pickle=False)
        matrices[k]=[a.shape[1],sha(file)]
    print(info,pairs,flush=True)
    put(D/'inventory.json',dict(info=info,total=len(meta),pairs=pairs,features=matrices,inputs=sha(RAW/'controls.json'),
            source=sha(D/'source.json'),method=sha(D/'corpus.py')))
if __name__=='__main__':run()
