"""Post-score integrity audit. Do not select any mapping by model performance."""
from evaluate import *
import zipfile
ZIP='56df86ae823f2a8953b84e5dd143d0058a1239ce4cfac7764efd48ba8e439346'
ARFF='0ddfa25b7267d1fb0d329789a1756bba8abd0dc600d7b448c89a5579567621e4'
SOURCE='https://dibt-research.unimol.it/report/readability/files/'
def fetch():
    import urllib.request
    for name,file,h in [('DatasetDorn.zip','DatasetDorn.zip',ZIP),('DATASET_DORN_EXTENSION.arff','earlier.arff',ARFF)]:
        path=RAW/file
        if not path.exists():
            with urllib.request.urlopen(SOURCE+name,timeout=60)as src:b=src.read(32_000_001)
            assert hashbytes(b)==h
            with path.open('xb')as f:f.write(b)
        assert sha(path)==h
def columns(z,language):
    names=sorted([f for f in z.namelist()if f.startswith('dataset/snippets/'+language+'/')and f.endswith('.jsnp')],
                   key=lambda s:int(Path(s).stem))
    numeric=[int(Path(k).stem) for k in names]
    assert numeric==list(range(numeric[0],numeric[0]+len(names)))
    raw=z.read('dataset/scores/'+language+'.csv').decode().splitlines()
    grams=[x.split(',') for x in raw]
    assert {len(q)for q in grams}=={len(names)+1}
    keys=[int(x[0]) for x in grams]
    assert len(set(keys))==len(keys)==5468
    rating_cols=[]
    for j,values in enumerate(zip(*grams,strict=True)):
        numbers=[int(x)for x in values if x]
        if j:assert min(numbers)>=1 and max(numbers)<=5
        observed=[x for x in numbers if 1<=x<=5]
        rating_cols.append(dict(mean=sum(observed)/len(observed),low=min(observed),high=max(observed),n=len(observed)))
    original=[z.read(f).decode('utf-8','replace') for f in names]
    return keys,original,rating_cols
def correspondence():
    fetch()
    doc=(RAW/'earlier.arff').read_text().lower()
    header,data=doc.split('@data')
    fields=[r.split()[1] for r in header.splitlines() if r.startswith('@attribute')]
    assert fields[-1]=='readable'
    n=fields.index('posnett-lines')
    arff=[v.split(',')for v in data.strip().splitlines()]
    dimensions=np.array([float(v[n])for v in arff])
    # Locate full language blocks by matching *only* code line counts. Never read the model during the join.
    rows={};sources={};cols={}
    identity=None
    with zipfile.ZipFile(RAW/'DatasetDorn.zip')as fp:
        assert sum(p.file_size for p in fp.infolist())<3000000
        for language in ('java','cuda','python'):
            ids,code,grades=columns(fp,language)
            if identity is not None:assert ids==identity
            identity=ids
            # Ignore empty trailing lines in the ARFF comparison. No removal in the code-content match.
            rows[language]=np.array([len(v.rstrip('\n\r').splitlines())for v in code])
            sources[language]=code
            cols[language]=grades
    contests={'/'.join(keys):int(np.count_nonzero(np.concatenate([rows[k]for k in keys])==dimensions))
               for keys in itertools.permutations(rows)}
    order=max(contests,key=contests.get)
    assert max(contests.values())>350 and list(contests.values()).count(max(contests.values()))==1
    all_means=np.array([x['mean']for k in order.split('/') for x in cols[k][1:]])
    all_shift=np.array([x['mean']for k in order.split('/') for x in cols[k][:-1]])
    binary=np.array([int(v[-1])for v in arff])
    def independent(y):
        a,b=y[binary==0],y[binary==1]
        good=int(np.sum(b[:,None]>a))
        tied=int(np.sum(b[:,None]==a))
        return dict(pair_count=len(a)*len(b),higher=good,ties=tied,agreement=(good+.5*tied)/(len(a)*len(b)),
            high_unreadable=float(a.max()),low_readable=float(b.min()))
    diagnostics=dict(reordered=independent(all_means),as_shifted=independent(all_shift))
    m=load(RAW/'controls.json')
    stats=Counter()
    aligned=[]; corrected=[]; seen=[]
    lang_counts=defaultdict(Counter)
    packaged=[]
    for filename in sorted(load(D/'source.json')['files']):
        if filename.startswith('Dorn_'):
            packaged.extend((filename.split('_')[1],r)for r in load(RAW/filename))
    for language in rows:
        look=defaultdict(list)
        for j,code in enumerate(sources[language]):
            look[signature(unicodedata.normalize('NFKC',code))[0]].append(j)
        for i,(l,r) in enumerate(packaged):
            if l!=language:continue
            k=signature(unicodedata.normalize('NFKC',r['code_snippet']))[0]
            occurrences=look.get(k,[])
            bucket='missing' if not occurrences else 'nonunique' if len(occurrences)>1 else 'matched'
            lang_counts[l][bucket]+=1
            stats[bucket]+=1
            if len(occurrences)!=1:continue
            j=occurrences[0]
            shifted,expected=cols[language][j:j+2]
            for label,v in [('shifted',shifted),('corresponding',expected)]:
                stats[label]+=int(abs(r['mean_score']-v['mean'])<1.e-8)
                stats[label+'_triple']+=int(abs(r['mean_score']-v['mean'])<1.e-8 and r['min_score']==v['low'] and r['max_score']==v['high'])
            aligned.append(i);corrected.append(expected['mean']);seen.append(r['mean_score'])
    verify_ids=ids_for(m,'test')
    assert all(m[verify_ids[i]]['setting'].startswith(packaged[i][0])for i in aligned)
    assert np.array_equal(np.array(seen),labels('test')[aligned])
    info=dict(attempted=len(packaged),match=stats,by_language=dict(lang_counts),archive_items=len(arff),
        first_column_unique=5468,identical_first_column=True,first_column_filtered_mean=cols['java'][0]['mean'],
        first_column_in_rating_range=cols['java'][0]['n'],line_count_comparison=contests,independent=diagnostics,
        available_ratings=sum(x['n']for z in cols.values()for x in z[1:]))
    return info,np.array(aligned),np.array(corrected)
def ids_for(rows,name):return np.array([j for j,x in enumerate(rows)if x['part']==name])
def study():
    assert pins()==load(D/'lock.json')
    assert sha(RAW/'test-predictions.json')==load(D/'forecast.json')['data']
    info,aligned,new=correspondence()
    meta,x=observations()
    chosen=ids_for(meta,'test')[aligned]
    family=np.array([meta[i]['family']for i in chosen])
    tags=np.array([meta[i]['setting']for i in chosen])
    z={k:np.asarray(p)[aligned]for k,p in load(RAW/'test-predictions.json').items()}
    assert len(chosen)==len(new)
    key_count=len(np.unique(family))
    weights=np.random.default_rng(2891).multinomial(key_count,[1./key_count]*key_count,size=5000).astype(float)
    grades={}
    for k,outcomes in [('as_published',labels('test')[aligned]),('realigned',new)]:
        summaries={};dist=[]
        for tag in sorted(set(tags)):
            sub=np.flatnonzero(tags==tag)
            i,j=np.triu_indices(len(sub),1)
            a,b=sub[i],sub[j]
            ok=outcomes[a]!=outcomes[b]
            a,b=a[ok],b[ok]
            delta=outcomes[a]-outcomes[b]
            measurements,boot=estimate(z,tags,a,b,np.sign(delta),abs(delta)>=1.-1.e-9,family,weights)
            dist.append(boot)
            summaries[tag]=dict(n=len(sub),pairs=len(a),large=int((abs(delta)>=1.-1.e-9).sum()),scores=measurements)
        mean={k:float(np.mean([v['scores'][k]['agree']for v in summaries.values()]))for k in z}
        categories={k:np.mean([s[k]for s in dist],axis=0)for k in dist[0]}
        grades[k]=dict(overall=mean,settings=summaries,interval=contrast(categories,SIMPLE))
    print(info,flush=True)
    for k,r in grades.items():print(k,round(r['overall'][MAIN],5),r['interval']['order'],
             [(s,round(v['scores'][MAIN]['agree'],4)) for s,v in r['settings'].items()],flush=True)
    put(D/'audit.json',dict(stats=info,original=sha(D/'results.json'),predictions=sha(RAW/'test-predictions.json'),
              earlier={'archive':ZIP,'features':ARFF},marks=grades,code=sha(D/'reconcile.py'),notes=sha(D/'reconciliation.md'),
              post_score=True))
if __name__=='__main__':study()
