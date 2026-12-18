"""Use exposed prior wording in a temporary fixture to exercise separation. No new authors or votes."""
from ticket_candidate import *
import subprocess,copy
def must_refuse(fn,*args):
    try:fn(*args)
    except (ValueError,AssertionError):return
    raise AssertionError('malformed structure accepted')
def run():
    from panels import groups
    key=sha(TRIAL)
    model=method(key)
    rows=groups()['wiki7']
    assert len(rows)==80
    ids=[hashbytes(('archived only '+str(i)).encode())[:32]for i in range(len(rows))]
    with tempfile.TemporaryDirectory()as name:
        d=Path(name)
        invisible=dict(targets={k:y for k,(y,_)in zip(ids,rows)},original='exposed wiki regression')
        payload=json.dumps(invisible,separators=(',',':'),sort_keys=True,ensure_ascii=True).encode()
        receipt=hashbytes(payload)
        public=dict(version=model['version'],answer_digest=receipt,seed=773602,
                    rows=[dict(id=k,request=t)for k,(_,t)in zip(ids,rows)])
        path=d/'requests.json'
        put(path,public)
        trial=sha(path)
        # No private file in the predictive processes. No contributor count is inferred.
        assert not (d/'private.json').exists()
        must_refuse(visible,path,'f'*64,key)
        must_refuse(visible,path,trial,'f'*64)
        for j in range(4):
            q=copy.deepcopy(public)
            if j==0:q['rows'][4]['answer']='blocked'
            if j==1:q['rows'][0]['id']=q['rows'][1]['id']
            if j==2:q['rows'][0]['request']=q['rows'][1]['request']
            if j==3:q['rows'].pop()
            altered=d/f'bad-{j}.json'
            put(altered,q)
            must_refuse(visible,altered,sha(altered),key)
        def process(script,*args):
            job=subprocess.run([sys.executable,'-B',str(script),*map(str,args)],cwd=script.parent,stdout=subprocess.PIPE,check=True)
            return job.stdout.decode().strip().splitlines()[-1]
        first=process(I/'review/intake.py','predict',path,trial)
        second=process(ROOT/'ticket_candidate.py','predict',path,trial,key)
        assert not(d/'private.json').exists()
        assert sha(d/'predictions.json')==first and sha(d/'settled-candidate.json')==second
        (d/'private.json').write_bytes(payload)
        must_refuse(grade,d,trial,key,'f'*64,second)
        must_refuse(grade,d,trial,key,first,'f'*64)
        result=grade(d,trial,key,first,second)
        ensure(not result['primary']['release']and not result['companion']['release']and not result['release'],'authority')
        info=load(ROOT/'open-intent.json')['scores']['even_odds']['details']['wiki7']
        for k,r in [('seven','base'),('stress','stress')]:
            for field,value in info[r].items():ensure(value==result['companion'][k][field],'storage mismatch')
        put(ROOT/'ticket-rehearsal.json',dict(status='archived language only',method=key,code=sha(Path(__file__)),
               rejected=8,new_requests=0,new_votes=0,private_file_during_prediction=False,observations=result,release=False))
        print(result['companion'],flush=True)
if __name__=='__main__':
    assert __debug__
    run()
