"""Retrospective lower bound on errors for deterministic site-local functions."""
from archive import D,json,collections
rows=[json.loads(line) for line in (D.parent/'checkpoint-02/observations.jsonl').read_text().splitlines()]
for scope in ('all','new','contrast'):
    total=errors=sites=examples=repeat=0
    for r in rows:
        mapping=collections.defaultdict(list)
        known={v for _,_,_,a,b,_,_ in r['pairs'][:8] for v in (a,b)}
        for j,(i,u,y,a,b,c,d) in enumerate(r['pairs']):
            if scope!='all' and (j<8 or u in (a,b) or a in known or b in known):continue
            if scope=='contrast' and (c==y)==(d==y):continue
            for v,w in [(a,c),(b,d)]:mapping[v].append((i,w))
        conflict=False
        for v,obs in mapping.items():
            total+=len(obs)
            repeat+=len(obs) if len(obs)>1 else 0
            counts=collections.Counter(w for i,w in obs)
            errors+=len(obs)-max(counts.values())
            if len(counts)>1:
                conflict=True
                if examples<2:
                    print(ascii((r['pkg'],r['name'],r['id'],r['site'],v,obs[0],next(t for t in obs if t[1]!=obs[0][1])))[:400])
                    examples+=1
        sites+=int(conflict)
    print(scope,total,'in repeated groups',repeat,'minimum exact output misses',errors,'conflicting sites',sites)

