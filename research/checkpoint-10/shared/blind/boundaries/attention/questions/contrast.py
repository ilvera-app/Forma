from score import *
from collections import defaultdict
def main():
    cases=json.loads((P/'all.json').read_text())
    log=json.loads((P/'queries.json').read_text())
    for d in range(2,6):
        X,orig,H,_=tasks(d)
        used=sorted({a for i,c in enumerate(cases) if c[3]==d for a,y in log[str(i)]['synth'] if a>=768})
        groups=defaultdict(list)
        for i,bits in enumerate(np.packbits(H[:,:768].astype('B'),axis=1)):groups[bits.tobytes()].append(i)
        hits=[]
        for group in groups.values():
            if len(group)<2:continue
            for j in used:
                if np.ptp(H[group,j])>0:
                    i=group[0];k=next(k for k in group if H[k,j]!=H[i,j])
                    hits.append((i,k,j));break
        print(d,'collisions split',len(hits))
        if hits:
            R=library(d)
            i,k,j=hits[0]
            print('input',X[j],'two rules',[(r>=len(R),R[r%len(R)]) for r in (i,k)])
if __name__=='__main__':main()
