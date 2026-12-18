"""Inspect failure modes on development only. No test access."""
from learn import *
from exact import top

def opened(name):
    ck=torch.load(C/name/'best.pt',map_location='cpu',weights_only=True)
    assert ck['id']==name and ck['inputs']==manifest()
    base=name.split('-')[0]
    net=Reader(base if base in ('weak','shallow') else 'shared')
    net.load_state_dict(ck['model'])
    return net.eval(),ck['epoch']

def error(pred,target):
    sel,op,terms=signature(pred)
    s,g,ref=signature(target)
    projection=sel!=s
    reduction=op!=g
    col=lambda items:sorted([x[0]for x in items])
    copied=lambda items:sorted([x[2]for x in items])
    comparison=lambda items:sorted([x[1] for x in items])
    if terms==ref:return ('S' if projection else '')+('A' if reduction else '') or 'ok'
    values=('#' if len(terms)!=len(ref) else 'C' if col(terms)!=col(ref) else
            'V' if copied(terms)!=copied(ref) else 'R' if comparison(terms)!=comparison(ref) else 'assignment')
    return ('S' if projection else '')+('A' if reduction else '')+values

@torch.inference_mode()
def inspect(names):
    d=Data('dev');g=labeled(d)
    source=grades('dev')
    public,relations=unlabelled('dev')
    nets,epochs=zip(*(opened(z)for z in names))
    counters=Counter()
    population=Counter()
    wrong=Counter()
    calibration=Counter()
    subset=Counter()
    records=[]
    top_counts=Counter()
    for ids in d.batches():
        f=d.batch(ids)
        b=tensors(f)
        terms=[n(b)for n in nets]
        s=tuple(torch.stack(e).mean(dim=0) for e in zip(*terms))
        p,score=decode(s,b)
        post=partition(s,b)
        prob=(score-post).clamp(max=0.).exp()
        for i,j in enumerate(ids):
            row=public[j]
            m=source[j]
            assert m['id']==row['id']
            table=relations[row['table']]
            target=m['target']
            pred=asprogram(d,j,p[i])
            code=error(pred,target)
            counters[code]+=1
            q=int(min(float(prob[i])*10,9))
            calibration[str(q)]+=1
            high=float(prob[i])>=.98
            subset['.98']+=int(high)
            subset['.98_wrong']+=int(high and code!='ok')
            if code!='ok':
                wrong[q]+=1
                choices=top(s,b['ptr'],len(table['header']),len(d.bank[j]),i,8)
                winners=[k for k,(w,t,seq) in enumerate(choices)
                       if signature(asprogram(d,j,[t,len(seq),*seq]))==signature(target)]
                rank=1+min(winners) if winners else '>8'
                top_counts[str(rank)]+=1
                records.append(dict(row=int(j),code=code,prob=float(prob[i]),rank=rank,prediction=pred))
            n=len(target['conds'])
            for k,include in [('all',True),('many',n>=2),('three',n>=3),('new',not m['prior'][3]),
                    ('new-literal',any(not any(str(r[a]).lower()==str(v).lower()for r in table['rows'])
                                              for a,op,v in target['conds']))]:
                if include:
                    population[k]+=1
                    subset[k]+=int(code=='ok')
    print(names,epochs,dict(counters.most_common(16)),flush=True)
    print(dict(population),dict(subset),dict(top_counts),dict(calibration),dict(wrong),flush=True)
    label='-'.join(z.split('-')[1] for z in names)+'-e'+'-'.join(map(str,epochs))
    put(D/('diagnosis-'+label+'.json'),dict(models=names,epochs=epochs,counts=counters,population=population,
                 conditional=subset,remaining_candidates=top_counts,cases=calibration,errors=wrong))
    put(RAW/('diagnosis-'+label+'.json'),records)
if __name__=='__main__':inspect(sys.argv[1:] or ['shared-1127-12-8-144'])
