import json,collections
D=json.load(open('data/terms.json'))
def walk(t,acc):
    if isinstance(t,list):
        if t and isinstance(t[0],str): acc['tag:'+t[0]]+=1
        if t and t[0]=='mcall' and isinstance(t[2],str): acc['mcall:'+t[2]]+=1
        if t and t[0]=='bin': acc['bin:'+t[1]]+=1
        for x in t: walk(x,acc)
    elif isinstance(t,dict):
        for v in t.values(): walk(v,acc)
tot=collections.Counter(); per=[]
for f in D['funcs']:
    acc=collections.Counter(); walk(f['fn'],acc)
    for k in acc: tot[k]+=1
    per.append((f['lib'],f['name'],acc))
for k,v in sorted(tot.items(),key=lambda x:-x[1]): print(k,v)
