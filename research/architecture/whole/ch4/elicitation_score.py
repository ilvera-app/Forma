from questions_for_people import *

def score_questions(name):
    locked=ROOT/f'active-lock-{name}.json'
    commit=load(ROOT/f'active-{name}.json')
    assert load(locked)==pins(name) and sha(locked)==commit['lock']
    dest=CACHE/f'active-{name}.npz'
    assert sha(dest)==commit['digest']
    xy=np.load(dest)
    x,y,(a,b,c),side,group,lang,_,report=data(name)
    i,l,r=xy['rows'].T
    assert (side[l]==side[r]).all() and (group[l]!=group[r]).all() and (lang[l]==lang[r]).all()
    truth=np.sign(y[c[i],l]-y[c[i],r])
    keep=truth!=0
    assert keep.sum()=={'sites':291087,'code':15139}[name]
    out={}
    for policy in POLICIES:
        hits=(1+xy[policy][:,keep]*truth[keep])*.5
        for n,row in enumerate(hits):out[policy+str(n)]=row
    assert all(np.array_equal(out[p+'0'],out['random0']) for p in POLICIES)
    for k in range(1,5):
        for p in POLICIES[1:]:out[p+str(k)+'_vs_random']=out[p+str(k)]-out['random'+str(k)]
    out['feedback']=out['consequence4']-out['consequence0']
    effects=comparisons(out,i[keep])
    cnt=commit['counts']['consequence']
    rates={k:round(v['mean'],5)for k,v in effects.items()if k[-1]in '014' or k in ('feedback','consequence4_vs_random')}
    trace=load(CACHE/f'active-traces-{name}.json')
    assert sha(CACHE/f'active-traces-{name}.json')==commit['examples']
    worst=0.
    for history in trace:
        w=np.array(history['initial'])
        for item in history['steps']:
            assert np.allclose(w,item['mass'])
            z=w*item['likelihood']
            w=z/z.sum()
            worst=max(worst,float(abs(w-item['new']).max()))
    assert worst<1.e-10
    save=cnt['skips']/cnt['steps']
    print(name,rates,round(save,4),flush=True)
    put(ROOT/f'active-scores-{name}.json',dict(scores=effects,check=sha(ROOT/f'active-{name}.json'),
        replay_error=worst,saved=save,remaining=cnt['steps']-cnt['skips'],unchanged_last=cnt['retired']/cnt['targets'],
        advantage=effects['consequence4_vs_random']['lo']>0,stop_saving=save>=.1,permission=None))
if __name__=='__main__':
    assert __debug__
    for name in sys.argv[1:]:score_questions(name)
