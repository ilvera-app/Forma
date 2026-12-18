"""Independent readout of top formulas. No executable text from the source corpus."""
from harness import *
from model import atoms
from policy import library
import importlib.util
spec=importlib.util.spec_from_file_location('audit08',P/'audit.py')
a08=importlib.util.module_from_spec(spec);spec.loader.exec_module(a08);scalar=a08.scalar
import re
def parse(s,lookup):
    if s in lookup:return lookup[s]
    if s.startswith('!('):return ~parse(s[2:-1],lookup)
    table=s.startswith('op')
    if table:
        op=np.array([v=='1' for v in s[2:6]])
        assert len(op)==4 and s[6]=='('
    else:assert s[0]=='('
    inside=s[7:-1] if table else s[1:-1]
    depth=0
    for i,c in enumerate(inside):
        if c=='(':depth+=1
        if c==')':depth-=1
        if depth==0 and inside.startswith(',' if table else ' AND ',i):
            u=parse(inside[:i],lookup);v=parse(inside[i+(1 if table else 5):],lookup)
            return op[u*2+v.astype('i1')] if table else u&v
    raise ValueError(s)
def main():
    manifest=json.loads((D/'manifest.json').read_text())
    X={d:inputs(d) for d in range(2,7)}
    t=list(rows('templates.jsonl'));truth={};occ=collections.Counter()
    old={};values={};atoms_by_d={}
    for d,gr in X.items():
        assert len(set(map(tuple,np.vstack([*gr,*grids(d)]))))==2560
        H=library(gr[2])
        old[d]={k.tobytes() for k in np.packbits(H.astype('u1'),axis=1)}
        a,_,names=atoms(gr[2]);atoms_by_d[d]=dict(zip(names,a))
        values[d]=[Engine(x,gr[2]) for x in gr[:2]]
    for i,d,g,h in manifest:
        truth[i]=np.array([bool(scalar(t[i][-1],v)) for v in X[d][2].tolist()])
        assert np.array_equal(truth[i],oracle(t[i][-1],X[d][2]))
    metrics={(i,r,m,n):(loss,acc,perfect) for i,r,m,n,loss,acc,perfect in rows('../checkpoint-09/metrics.jsonl')}
    programs={};active={};ops=collections.Counter();samples=[];negative=[]
    with (D/'forecasts.bin').open('rb') as f:
        for j,(i,r,m,seq,num,elapsed,names) in enumerate(rows('../checkpoint-09/records.jsonl')):
            d=t[i][3]
            pred=np.frombuffer(f.read(4096),dtype='<f4').reshape(2,512)
            if j%89==0 and m!='chain_replay':
                replay,output,_=values[d][r].run(m,lambda k:bool(scalar(t[i][-1],X[d][r][k].tolist())))
                assert [list(v) for v in replay]==seq and np.allclose(output[32][0],pred[1],atol=1e-6)
                occ['replays']+=1
            if m=='fuse':active[i,r]=seq
            if m=='chain_replay':assert active[i,r]==seq
            if m=='old':continue
            for n,s in zip([16,32],names):
                result=parse(s,atoms_by_d[d])
                if m=='fuse' and n==32:
                    ops.update(re.findall('op([01]{4})',s))
                    programs[i,r]=(s,np.array_equal(truth[i],result))
                occ['parsed']+=1
    print('scalar',len(truth)*512,'operations',dict(ops))
    for i,d,g,h in manifest:
        possible=np.packbits(truth[i]).tobytes() in old[d]
        occ['old candidate']+=int(possible)
        def exact(m,n):return all(metrics[i,r,m,n][2] for r in range(2))
        good=exact('fuse',32);first=exact('fuse',16)
        occ['new perfect']+=int(good and not possible)
        occ['gained 16-32']+=int(good and not first);occ['lost 16-32']+=int(first and not good)
        occ['both top exact']+=int(all(programs[i,r][1] for r in range(2)))
        occ['both same top']+=int(programs[i,0][0]==programs[i,1][0])
        occ['perfect with table in at least one top']+=int(good and any('op' in programs[i,r][0] for r in range(2)))
        if good and not possible and all(programs[i,r][1] for r in range(2)):
            samples.append((i,t[i][0],t[i][-1],programs[i,0][0],programs[i,1][0]))
        gain=np.mean([metrics[i,r,'old',32][0]-metrics[i,r,'fuse',32][0] for r in range(2)])
        negative.append((gain,i,t[i][0],t[i][-1],programs[i,0][0]))
    print(occ)
    print('new exact with two correct top programs',len(samples))
    for s in samples[:4]+[v for v in samples if 'op' in v[3]][:3]:print(ascii(s)[:450])
    for s in sorted(negative)[:3]:print(ascii(s)[:450])
if __name__=='__main__':main()

