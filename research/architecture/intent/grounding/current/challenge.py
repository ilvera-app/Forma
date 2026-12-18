"""Descriptive stress slices. No changes to the previously ranked outputs."""
from cohorts import *
def main():
    grade=json.loads((D/'grades.json').read_text())
    inputs={k:q for _,k,_,q,_ in requests()+fresh()}
    report={}
    for cohort in ('python','transfer'):
        sub=[r for r in grade if r['cohort']==cohort]
        groups={'name absent':[],'name present':[],'multi-file':[]}
        for r in sub:
            q=inputs[r['id']].lower()
            literal=any(path.rsplit('/',1)[-1].lower() in q for path in r['gold'])
            groups['name present' if literal else 'name absent'].append(r)
            if len(r['gold'])>1:groups['multi-file'].append(r)
        report[cohort]={}
        for name,cases in groups.items():
            report[cohort][name]=dict(n=len(cases),**{method:sum(c['ranks'][method]<=5 for c in cases)
                    for method in ('path','bm25','source','recent')})
    print(report)
    (D/'challenge.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
