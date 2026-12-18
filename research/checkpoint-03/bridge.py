"""Apply the string learner unchanged to the original tagged intervention records."""
from text_test import D,json,learn,collections
from text_audit import template
import sys
sys.path.insert(0,str(D.parent/'checkpoint-02'))
from score import groups,read
rows=read()
scores=collections.defaultdict(list)
for row,group in zip(rows,groups(rows)):
    train=[(v,w) for _,_,_,a,b,c,d in row['pairs'][:8] for v,w in [(a,c),(b,d)]]
    x,y=zip(*train)
    for name,f in [('copy',lambda a:a),('template',template(x,y)),('simple',learn(x,y,False)),('context',learn(x,y))]:
        for _,u,z,a,b,c,d in row['pairs'][8:]:
            if u in (a,b) or a in x or b in x:continue
            p,q=f(a),f(b)
            for ref,v in [('actual',z),('predicted',f(u))]:
                delta=int(p!=v)-int(q!=v)
                sign=int(c!=z)-int(d!=z)
                scores[name,ref].append((group,sign,delta,int(p==c)+int(q==d),int((p!=v)==(c!=z))+int((q!=v)==(d!=z))))
for key,vals in scores.items():
    by=collections.defaultdict(list)
    for group,s,t,_,_ in vals:
        if s:by[group].append((1+s*t)/2)
    flat=sum(by.values(),[])
    assert len(flat)==268
    print(key,'all new pairs',len(vals),'exact values',sum(v[3] for v in vals),'correct change flags',sum(v[4] for v in vals),'of',2*len(vals),'contrasts',len(flat),'wins ties losses',flat.count(1),flat.count(.5),flat.count(0),'rank',round(sum(flat)/len(flat),4),'families',len(by),'macro',round(sum(sum(b)/len(b) for b in by.values())/len(by),4))

