"""Additional challenge for the whole-turn fallback. Identical replies, different prior intentions."""
from stable_links import *
from itertools import product
def run():
    sources=[('test','Test Forest.'),('build','Compile Forest.'),('speed','Benchmark Forest.'),
             ('print','Print Forest.'),('translate','Translate Forest.'),('backup','Back up Forest.'),
             ('install','Install Forest.'),('restart','Restart Forest.')]
    past=['We tested Forest before lunch.','Forest was already compiled.','I benchmarked Forest earlier.',
          'I printed Forest yesterday.','Someone translated Forest last week.','We backed up Forest last year.',
          'I installed Forest ages ago.','Forest was restarted yesterday.']
    cases=sources+[(None,s) for s in past]
    replies=[(1,'Do the same for Brook.'),(2,'Skip that step for Brook.'),
             (1,'Repeat it for Brook too.'),(2,"Please don't do that on Brook.")]
    names=['Forest','Brook','Sunset']
    ex=[(names,2,s,None) for _,s in cases+replies]
    enc=Encoder()
    all_records=events(ex,enc.embed([words(s) for _,_,s,_ in ex]))
    result={}
    raw=all_records
    for mode in ['retained','normalized']:
        all_records=raw if mode=="retained" else normalized(ex,enc)
        proposed=[]
        for i,j in product(range(len(cases)),range(len(replies))):
            a=all_records[i]
            b=all_records[len(cases)+j]
            n=len(words(ex[i][2]))
            assigned=retained(a,b,n)
            proposed.append(assigned)
        c=Counter()
        for (i,j),ans in zip(product(range(len(cases)),range(len(replies))),proposed):
            action=cases[i][0]
            if action:
                gold={'0'+action,'1'+('!' if replies[j][0]==2 else '')+action}
                c['clear']+=int(set(ans['edges'])==gold and not ans['unresolved'] and bool(ans['links']))
                c['lost']+=sum('!' in z for z in gold-set(ans['edges']))
            else:
                c['open']+=int(bool(ans['unresolved']) and not ans['edges'])
                c['false_copy']+=int(bool(ans['links']))
        print(mode,c)
        result[mode]=dict(counts=c,proposed=proposed)
    (ROOT/'retained.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':run()
