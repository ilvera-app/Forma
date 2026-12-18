"""Generic tabular observations. No chosen table, column or predicate names."""
import sqlite3,json,hashlib
from collections import defaultdict
def quote(x):return '"'+x.replace('"','""')+'"'
def opaque(x):return hashlib.sha256(json.dumps(x).encode()).hexdigest()[:16]
def flat(x,path=()):
    if isinstance(x,str) and x.lstrip().startswith(('[','{')):
        try:x=json.loads(x)
        except (ValueError,RecursionError):pass
    def walk(v,k):
        if isinstance(v,dict):
            for a,b in v.items():yield from walk(b,k+(a,))
        elif isinstance(v,list):
            for i,b in enumerate(v):yield from walk(b,k+(i,))
        elif type(v) in (str,float,int):yield k,str(v)
    yield from walk(x,path)

def snapshot(conn,links=True):
    tables={}
    refs={}
    for name, in conn.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'"):
        cols=list(conn.execute('pragma table_info('+quote(name)+')'))
        pk=[c[1] for c in cols if c[5]]
        if len(pk)!=1:continue
        names=[c[1] for c in cols]
        tables[name]=(pk[0],{})
        for row in conn.execute('select * from '+quote(name)):
            values=dict(zip(names,row))
            tables[name][1][values[pk[0]]]=values
        refs[name]=list(conn.execute('pragma foreign_key_list('+quote(name)+')'))
    rows={}
    dictionary={}
    for table,(pk,data) in tables.items():
        for rid,row in data.items():
            result={}
            def add(values,path):
                for k,v in values.items():
                    for p,content in flat(v,path+(k,)):
                        key=opaque(p)
                        dictionary[key]=p
                        result[key]=content
            add(row,(table,))
            if links:
                for _,_,parent,col,dest,*_ in refs[table]:
                    if parent in tables and dest==tables[parent][0] and row[col] in tables[parent][1]:
                        add(tables[parent][1][row[col]],(table,col,parent))
            rows[opaque([table,rid])]=result
    return rows,dictionary

def fit(experiments):
    # Require each control to independently vary and be recoverable across every new observation.
    width=len(experiments[0][0])
    for j in range(width):
        assert any(a[j]!=b[j] and all(a[k]==b[k] for k in range(width) if j!=k)
                   for a,_ in experiments for b,_ in experiments)
    possible=None
    for controls,observations in experiments:
        current=set()
        for obs in observations.values():
            groups=[{k for k,v in obs.items() if v==str(x)} for x in controls]
            if all(groups):
                current.update((j,k) for j,group in enumerate(groups) for k in group)
        possible=current if possible is None else possible & current
    return [sorted(k for i,k in possible if i==j) for j in range(width)]

def decide(mapping,controls,rows):
    if len(mapping)!=len(controls) or not all(mapping):return 'unknown',[]
    hits=[idx for idx,row in rows.items() if all(all(row.get(col)==str(value) for col in cols)
                           for cols,value in zip(mapping,controls))]
    return ('confirmed' if len(hits)==1 else 'unknown'),hits
