"""Audit storage precision, by raw code match alone. Keep the 1e-8 report and full residuals."""
from reconcile import *
def precision():
    fetch()
    by={}
    with zipfile.ZipFile(RAW/'DatasetDorn.zip') as archive:
        for language in ('java','cuda','python'):
            _,sources,ratings=columns(archive,language)
            ix=defaultdict(list)
            for i,program in enumerate(sources):
                ix[signature(unicodedata.normalize('NFKC',program))[0]].append(i)
            matches=[]
            for path in sorted(RAW.glob('Dorn_'+language+'_*.json')):
                for row in load(path):
                    k=signature(unicodedata.normalize('NFKC',row['code_snippet']))[0]
                    if len(ix[k])!=1:continue
                    j=ix[k][0]
                    source=row['mean_score']
                    a,b=ratings[j],ratings[j+1]
                    difference=abs(a['mean']-source)
                    bound=float(np.spacing(np.float32(a['mean'])))/2+5.01e-11
                    matches.append(dict(previous=difference,proper=abs(b['mean']-source),threshold=bound,
                          prev_precision=difference<=bound,cur_precision=abs(b['mean']-source)<=bound,
                          agrees=np.float32(a['mean'])==np.float32(source),margin=abs(difference-abs(b['mean']-source)),
                          low_high=(a['low']==row['min_score'] and a['high']==row['max_score'])))
            by[language]=dict(n=len(matches),at_1e8=sum(m['previous']<1.e-8 for m in matches),
                    at_1e6=sum(m['previous']<1.e-6 for m in matches),as_float=sum(bool(m['agrees']) for m in matches),
                    previous_in_bound=sum(m['prev_precision'] for m in matches),proper_in_bound=sum(m['cur_precision']for m in matches),
                    min_max_preceding=sum(m['low_high']for m in matches),maximum_preceding_error=max(m['previous']for m in matches),
                    minimum_own_error=min(m['proper']for m in matches))
    result=dict(by_language=by,code=sha(D/'rounding.py'),audit=sha(D/'audit.json'))
    print(by)
    put(D/'rounding.json',result)
if __name__=='__main__':precision()
