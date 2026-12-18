import re,subprocess,sys,os
def blocks(fn, env):
    out=subprocess.run(["lean",fn],capture_output=True,text=True,env=env).stdout
    errs=[int(m.group(1)) for m in re.finditer(r"^%s:(\d+):\d+: error"%re.escape(os.path.basename(fn)),out,re.M)]
    lines=open(fn).read().split('\n')
    marks=[(i+1,re.match(r"--\s*([A-Z]\d+):",l).group(1)) for i,l in enumerate(lines) if re.match(r"--\s*[A-Z]\d+:",l)]
    allb=[m[1] for m in marks]
    hit={}
    for e in errs:
        b=None
        for ln,name in marks:
            if ln<=e: b=name
        hit[b]=hit.get(b,0)+1
    missing=[b for b in allb if b not in hit]
    return allb,hit,missing
if __name__=="__main__":
    env=dict(os.environ)
    for fn in sys.argv[1:]:
        allb,hit,missing=blocks(fn,env)
        print(fn,"blocks:",allb,"errors by block:",hit,"MISSING (no error!):",missing)
