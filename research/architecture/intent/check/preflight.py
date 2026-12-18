"""Audit only. No weights or historical inputs change. Exit 1 for a blocked dataset."""
import json,re,sys
from collections import Counter
from corpus import D,rows
sys.path.insert(0,str(D.parent/'relations'))
from generate import training

def audit(records):
    counts=Counter()
    for names,text,assigned in records:
        words=set(re.findall(r"[\w]+(?:-[\w]+)*|[^\w\s]",text.casefold()))
        counts[bool(words.intersection(n.casefold() for n in names)),bool(assigned)]+=1
    cells={str(named):[counts[named,False],counts[named,True]] for named in [False,True]}
    # Proposed screen for a controlled training comparison, not deployment prevalence.
    failures=[k for k,(n,p) in cells.items() if not n+p or min(n,p)<0.2*(n+p)]
    return dict(background_then_assigned=cells,blocked_strata=failures)

def matched():
    # Factorial sanity control only. Keep the two uses of each directive together.
    for name in ['River','Kite']:
        for target in [name,'the selected project']:
            for action in ['test','benchmark']:
                for goal in [False,True]:
                    sentence='Please '+action+' '+target+'.'
                    text=('Current request: ' if goal else 'Previous message: ')+sentence
                    yield [name],text,goal

def main():
    old=audit((names,text,labels) for names,_,text,labels in training())
    diagnostic=audit(([x['item']],x['message'],r) for x,(_,r,e,a) in rows() if not a and not e)
    control=audit(matched())
    assert old['blocked_strata'] and diagnostic['blocked_strata'] and not control['blocked_strata']
    report=dict(original=old,authored_messages=diagnostic,artificial_balance_control=control)
    print(json.dumps(report,indent=2))
    (D/'preflight.json').write_text(json.dumps(report,indent=2)+'\n')
    return int(bool(old['blocked_strata']))

if __name__=='__main__':sys.exit(main())
