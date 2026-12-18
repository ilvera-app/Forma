from pathlib import Path
import sys,time,json,random,itertools,collections,importlib.util
from rules import fit,predict
D=Path(__file__).resolve().parent
def previous(n):
    spec=importlib.util.spec_from_file_location('cp'+n,D.parent/('checkpoint-'+n)/'score.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
memory=previous('04').fit
groups=previous('02').groups
def read():
    return [json.loads(l) for l in (D/'grid.jsonl').read_text().splitlines()]
def witness(train,j):
    seen={}
    for x,v,y in train:
        z=(x,v)[j]
        if y is not None and seen.setdefault(z,y)!=y:return True
    return False
def split(r):
    pool=r['pool'];m=len(pool)
    n=m-max(2,m//3) if m>=4 else m
    tr=[];parts=collections.defaultdict(list)
    for c in r['calls']:
        x=c['ctx'][0]
        if c['i']<32:
            for j in range(n):
                if (c['i']+j)%4:tr.append((x,pool[j],c['ys'][j]))
            parts['pair'].append((c,[j for j in range(n) if (c['i']+j)%4==0]))
        else:
            parts['call'].append((c,list(range(n))))
            if n<m:parts['new'].append((c,list(range(n,m))))
    return tr,parts
def main():
    rows=read();rng=random.Random(44);start=time.perf_counter()
    saved=[];examples={};e=collections.Counter()
    for r,family in zip(rows,groups(rows)):
        tr,parts=split(r)
        dual=witness(tr,0) and witness(tr,1)
        xp={x for x,v,y in tr if y!=None};vp={v for x,v,y in tr if y!=None}
        known={y for x,v,y in tr if y!=None}
        rules=fit(tr)
        mem=memory([(v,[x],y) for x,v,y in tr],[-1,0])
        e['sites']+=1;e['dual']+=dual;e['missing_train']+=sum(y==None for x,v,y in tr)
        for tag,items in parts.items():
            items=[(c,js) for c,js in items if js]
            calls=[c['ctx'][0] for c,js in items];rng.shuffle(calls)
            counts=collections.defaultdict(collections.Counter)
            for (c,js),other in zip(items,calls):
                x=c['ctx'][0]
                if tag=='pair':js=[j for j in js if x in xp and r['pool'][j] in vp]
                vs=[r['pool'][j] for j in js];yy=[c['ys'][j] for j in js]
                preds={name:[predict(rule,x,v) for v in vs] for name,rule in zip(['single','gate','joint'],rules)}
                preds['memory']=[mem(v,[x]) for v in vs]
                for name,rule in zip(['shuffle_gate','shuffle_joint'],rules[1:]):
                    preds[name]=[predict(rule,other,v) for v in vs]
                for name,pp in preds.items():
                    st=counts[name]
                    for v,y,p in zip(vs,yy,pp):
                        hit=y!=None and p==y
                        novel=y!=None and y not in known
                        st.update(n=1,hit=int(hit),missing=int(y==None),novel=int(novel),novelhit=int(novel and hit))
                    for a,b in itertools.combinations(range(len(vs)),2):
                        if None in [yy[a],yy[b]] or c['ctx'][1] in (vs[a],vs[b]):continue
                        if (yy[a]==c['y'])==(yy[b]==c['y']):continue
                        t=(int(pp[a]!=c['y'])-int(pp[b]!=c['y']))*(int(yy[a]!=c['y'])-int(yy[b]!=c['y']))
                        if pp[a] is None or pp[b] is None:t=0
                        st.update(contrast=1,rank=(1+t)/2,ties=int(t==0))
                if dual and tag=='new':
                    for k,y in enumerate(yy):
                        if y is None:continue
                        for name in ['gate','joint']:
                            if preds[name][k]==y and preds['single'][k]!=y:
                                examples.setdefault((name,r['id']),(r['pkg'],r['name'],x,vs[k],y,preds['single'][k],rules[1 if name=='gate' else 2]))
                        if all(preds[m][k]!=y for m in ['single','gate','joint']):
                            examples.setdefault(('failure',r['id']),(r['pkg'],r['name'],x,vs[k],y,preds['joint'][k]))
            if counts['single']['n']:
                saved.append(dict(tag=tag,dual=dual,family=str(family),id=r['id'],site=r['site'],pkg=r['pkg'],name=r['name'],rules=rules,counts=counts))
    print(e,'seconds',round(time.perf_counter()-start,3))
    (D/'metrics.json').write_text(json.dumps(saved))
    for dual in (False,True):
        for tag in ['pair','call','new']:
            ss=[r for r in saved if r['tag']==tag and (not dual or r['dual'])]
            print('dual' if dual else 'all',tag,len(ss),'families',len({r['family'] for r in ss}))
            for name in ['single','memory','gate','joint','shuffle_gate','shuffle_joint']:
                s=collections.Counter();fam=collections.Counter()
                for r in ss:
                    c=r['counts'][name];s.update(c);fam[r['family']]+=c['hit']-r['counts']['single']['hit']
                print(name,*[s[k] for k in ('hit','n','missing','novelhit','novel','rank','contrast','ties')],'W/L',sum(v>0 for v in fam.values()),sum(v<0 for v in fam.values()))
    for kind in ['joint','gate','failure']:
        for k in [k for k in examples if k[0]==kind][:4]:print(ascii((k,examples[k]))[:360])
if __name__=='__main__':main()

