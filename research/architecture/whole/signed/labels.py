"""Translate reference ASTs into a restricted set of observable program obligations. No SQL execution."""
from storehouse import *
import sqlglot
from sqlglot import exp
OPS=['count','sum','avg','max','min','distinct','where','having','group','limit','order','join',
     'union','intersect','except','or','and','like','between','in','nested','exclusion']
NEGATIVE={'neq','except','not'}
def extract(source,catalog):
    roots=sqlglot.parse(source,read='sqlite')
    if len(roots)!=1 or roots[0]is None:raise ValueError('statement')
    tree=roots[0]
    tags=Counter(x.key for x in tree.walk())
    if not tags['select']:raise ValueError('selection')
    tables={t['literal'].casefold():i for i,t in enumerate(catalog['tables'])}
    names={x.name.casefold() for x in tree.find_all(exp.Table)}
    if not names or not names<=tables.keys():raise LookupError('participant')
    ops=[int(tags[k]>0)for k in OPS[:-2]]
    ops.extend([int(tags['select']>1),int(any(tags[k]for k in NEGATIVE))])
    return dict(ops=ops,tables=sorted(tables[v]for v in names),negative=sorted(set(tags)&NEGATIVE))
def examples():
    t=dict(tables=[dict(literal='input_a'),dict(literal='input_b')])
    sample=[
      ('select count(*) from input_a where x != 7',{'count','where','exclusion'},[0]),
      ("select x from input_a a where a.z = 'not a phrase to execute'",{'where'},[0]),
      ('SELECT * FROM input_a WHERE id NOT IN (SELECT id FROM input_b)',{'where','in','nested','exclusion'},[0,1]),
      ('SELECT id FROM input_a EXCEPT SELECT id FROM input_b',{'except','nested','exclusion'},[0,1]),
      ('SELECT avg(a.z),max(b.z) FROM input_a a JOIN input_b b ON a.id=b.id GROUP BY b.name HAVING count(*)>1 ORDER BY b.name LIMIT 2',
       {'avg','max','count','join','group','having','order','limit'},[0,1]),
      ('SELECT * FROM input_a WHERE x <> 1 OR y between 10 and 25',{'where','or','between','exclusion'},[0]),
      ('SELECT DISTINCT a.x FROM input_a a WHERE x IS NOT NULL AND y LIKE "a%"',{'distinct','where','exclusion','and','like'},[0])]
    for q,roles,ids in sample:
        e=extract(q,t)
        assert e['tables']==ids and {k for k,y in zip(OPS,e['ops'])if y}==roles,(e,roles)
def targets(part):
    cases,catalogs=inputs(part)
    upstream=data('validation' if part=='test'else 'train',True)
    statements={identifier(db,i,q):s for i,(db,q,s)in enumerate(upstream)}
    out=[]
    errors=Counter()
    for r in cases:
        try:target=extract(statements[r['id']],catalogs[r['catalog']])
        except (ValueError,LookupError,sqlglot.errors.SqlglotError)as e:
            errors[type(e).__name__]+=1
            target=None
        out.append(target)
    return out,dict(errors)
def get(part):
    if part not in ('fit','dev'):raise ValueError('unknown supervision')
    f=RAW/(part+'-targets.json')
    m=load(D/'references.json')
    assert m['source']==sha(D/'labels.py')and sha(f)==m[part]['labels']
    return load(f)
if __name__=='__main__':
    assert __debug__ and sqlglot.__version__=='30.40.0'
    examples()
    result=dict(source=sha(D/'labels.py'),dependency=sha(D/'requirements.txt'),version=sqlglot.__version__)
    for part in ('fit','dev'):
        y,errors=targets(part)
        counts=Counter(k for t in y if t for k,x in zip(OPS,t['ops']) if x)
        f=RAW/(part+'-targets.json')
        put(f,y)
        result[part]=dict(n=len(y),unavailable=errors,labels=sha(f),counts=counts)
        print(part,len(y),errors,counts,flush=True)
    put(D/'references.json',result)
