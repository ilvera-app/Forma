"""No held native closure or grading until every membership-only forecast is frozen."""
from interfaces import *
FILES=('protocol.md','algebra.md','final.md','interfaces.py','machine.py','latent.py','simple.py',
       'native.py','proof.py','checks.py','checks.json','trial.py','seal.py','compare.py')
def pin():
    from trial import output,evaluated
    return dict(code={k:sha(D/k)for k in FILES},tested=versions(),held=HELD_LIST,
                dev={k:dict(first=sha(output(k)),grade=sha(evaluated(k)))for k in DEV})
HELD_LIST=list(HELD+LIMIT)
def check_method():
    require(load(D/'reader-lock.json')==pin(),'changed method')
def freeze():
    from trial import output,evaluated,method
    from native import record
    if not (D/'reader-lock.json').exists():
        for name in HELD_LIST:
            require(not any(f.exists()for f in [record(name),output(name),evaluated(name)]),'held observations already available')
    checks=load(D/'checks.json')
    for f,h in checks['code'].items():require(sha(D/f)==h,'incorrect test version')
    for name in DEV:
        require(load(output(name))['method']==method()and load(evaluated(name))['grade']['blind']['exact'],'missing development validation')
    put(D/'reader-lock.json',pin())
    check_method()

def signatures():
    from trial import output,method
    out={}
    for name in HELD_LIST:
        f=output(name)
        r=load(f)
        require(r['subject']==name and r['method']==method(),'unbound prediction')
        out[name]=sha(f)
    return dict(choices=out,sources=sha(D/'reader-lock.json'))

def check_blind():
    check_method()
    require(load(D/'forecasts.json')==signatures(),'forecast not sealed')
def close():
    check_method()
    put(D/'forecasts.json',signatures())
    check_blind()
    print('sealed',len(HELD_LIST),sha(D/'forecasts.json'),flush=True)
if __name__=='__main__':
    assert __debug__
    for step in sys.argv[1:]:
        dict(freeze=freeze,close=close,verify=check_blind)[step]()
