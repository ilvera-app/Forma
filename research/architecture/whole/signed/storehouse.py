"""Expose questions and catalogs only. Keep the final reference requests inside the grading stage."""
import sys,json,re,hashlib,unicodedata
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
RAW=D/'raw'
sys.path[:0]=[str(D.parents[1]/'intent/independent/vendor'),str(D/'vendor'),str(D.parent)]
from releases import sha,load,put,hashbytes
SALT='forma-signed-database-v1/'
def digest(x):return hashbytes(json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode())
def norm(s):return ' '.join(re.findall(r'\w+',unicodedata.normalize('NFKC',s).casefold().replace('_',' ')))
def verify():
    m=load(D/'source.json')
    assert m['protocol']==sha(D/'protocol.md')and m['loader']==sha(D.parent/'releases.py')
    for f,h in m['files'].items():assert sha(RAW/f)==h['digest']
def data(part,labels=False):
    if part not in ('train','validation'):raise ValueError('unknown source')
    if labels and part=='validation':
        from score import ensure_predictions
        ensure_predictions()
    verify()
    import duckdb
    fields='db_id, question'+(', query' if labels else '')
    with duckdb.connect(':memory:',config={'threads':1,'preserve_insertion_order':True})as con:
        return con.execute('select '+fields+' from read_parquet(?)',[str(RAW/(part+'.parquet'))]).fetchall()
def identifier(db,i,question):
    return digest([db,i,question])
def emit():
    all_data={s['db_id']:s for s in load(RAW/'tables.json')}
    train=data('train')
    test=data('validation')
    groups=sorted(set(x[0]for x in train),key=lambda d:digest(SALT+d))
    assert len(groups)==140 and not set(groups)&{d for d,q in test}
    tuning=set(groups[:28])
    population={'fit':[],'dev':[],'test':[]}
    for records,source in ((train,'train'),(test,'validation')):
        for i,(db,q)in enumerate(records):
            k='test'if source=='validation'else 'dev' if db in tuning else 'fit'
            population[k].append(dict(id=identifier(db,i,q),request=q,catalog=digest(db)))
    catalogs={}
    for db in {x[0]for x in train+test}:
        part=all_data[db]
        count=len(part['table_names'])
        edges=set()
        for u,v in part['foreign_keys']:
            a,b=part['column_names'][u][0],part['column_names'][v][0]
            if a!=b:edges.add(tuple(sorted([a,b])))
        assert all(0<=a<b<count for a,b in edges)
        properties=[[]for _ in range(count)]
        for (i,col),(_,original),t in zip(part['column_names'],part['column_names_original'],part['column_types'],strict=True):
            if i>=0:properties[i].append([col,original,t])
        tables=[dict(name=n,literal=t,fields=p)for n,t,p in zip(part['table_names'],part['table_names_original'],properties,strict=True)]
        catalogs[digest(db)]=dict(tables=tables,relations=[list(x)for x in sorted(edges)])
    put(RAW/'catalog.json',catalogs)
    report={'source':sha(D/'source.json'),'catalog':sha(RAW/'catalog.json'),'code':sha(D/'storehouse.py')}
    fit_prompts={norm(x['request'])for x in population['fit']}
    fit_names={tuple(sorted(norm(z['literal'])for z in catalogs[s]['tables']))for s in {x['catalog']for x in population['fit']}}
    for k,rows in population.items():
        path=RAW/(k+'-inputs.json')
        put(path,rows)
        unique={r['catalog']for r in rows}
        report[k]=dict(hash=sha(path),cases=len(rows),databases=len(unique),tables=sum(len(catalogs[u]['tables'])for u in unique),
            widest=max(len(catalogs[u]['tables'])for u in unique),
            repeats=None if k=='fit'else sum(norm(v['request']) in fit_prompts for v in rows),
            same_names=None if k=='fit'else sum(tuple(sorted(norm(z['literal'])for z in catalogs[v['catalog']]['tables']))in fit_names for v in rows))
    print(report,flush=True)
    put(D/'population.json',report)
def inputs(k):
    m=load(D/'population.json')
    case=RAW/(k+'-inputs.json')
    assert m['catalog']==sha(RAW/'catalog.json') and m[k]['hash']==sha(case)and m['code']==sha(D/'storehouse.py')
    return load(case),load(RAW/'catalog.json')
if __name__=='__main__':emit()
