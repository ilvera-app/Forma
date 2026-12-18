import json,sys
for tag in sys.argv[1:]:
    n=b=r=w=ro=0;wall=chk=0
    for l in open('out/%s.jsonl'%tag):
        x=json.loads(l);n+=1;wall+=x['wall'];b+=x['built'];r+=x['right'];w+=x['wrong'];ro+=x['n_roots'];chk+=x['st']['check_s']
    print(tag,'proj',n,'roots',ro,'built',b,'right',r,'WRONG',w,'wall %.0fs check %.0fs'%(wall,chk))
