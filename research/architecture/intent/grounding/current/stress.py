"""Descriptive stress slices, original-order labels checked against stored paths."""
from focus import *
def main():
    keygroups={'python':requests(),'transfer':fresh(),'extra':holdout()}
    prompts={k:q for g in keygroups.values() for _,k,c,q,d in g}
    prior={r['id'] for r in json.loads((D/'grades.json').read_text()) if r['archive_miss']}
    predictions=json.loads((D/'focus-predictions.json').read_text())
    grade={r['id']:r for r in json.loads((D/'focus-grades.json').read_text())}
    actual={}
    for r in predictions:
        key=r['id']
        with np.load((cache if (cache/(key+'.npz')).exists() else D/'unseen')/(key+'.npz')) as file:
            names=file['paths'].tolist()
        targets=set(grade[key]['gold'])
        top={names[i] for i in r['ranks']['passage'][:5]}
        hit=bool(top & targets)
        assert hit==(grade[key]['ranks']['passage']<=5)
        actual[key]=dict(hit=hit,all_paths=bool(targets) and targets<=top,multiple=len(targets)>1,
          no_name=not any(p.rsplit('/',1)[-1].lower() in prompts[key].lower() for p in targets))
    report={}
    for name,g in keygroups.items():
        subset=[actual[r[1]] for r in g]
        report[name]=dict(no_name=sum(t['no_name'] for t in subset),
          no_name_hits=sum(t['no_name'] and t['hit'] for t in subset),
          multiple=sum(t['multiple'] for t in subset),
          multiple_any=sum(t['multiple'] and t['hit'] for t in subset),
          multiple_all=sum(t['multiple'] and t['all_paths'] for t in subset))
    report['archive_misses']=[sum(actual[k]['hit'] for k in prior),len(prior)]
    print(report)
    (D/'stress.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
