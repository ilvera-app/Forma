"""Black-box membership queries over a fixed set of possible effects. Never performs a plan."""
import random

def bits(mask):
    while mask:
        value=mask&-mask
        yield value
        mask^=value

class Unresolved(Exception):pass

def recover(width,positive,negative,judge,*,budget=None,mode='guided',seed=129049):
    if width<=0 or mode not in ('scan','guided','anchor','split'):raise ValueError('invalid protocol')
    all_bits=(1<<width)-1
    if not (0<=positive<=all_bits and 0<=negative<=all_bits):raise ValueError('invalid proposal')
    if mode=='split':positive=negative=0
    history={}
    def query(plan):
        if plan not in history:
            if budget is not None and len(history)>=budget:raise Unresolved('budget')
            evidence=judge(plan)
            if type(evidence) is not bool:raise Unresolved('no answer')
            history[plan]=evidence
        return history[plan]
    def candidates():
        yield from (positive,all_bits^negative,0,all_bits)
        rand=random.Random(seed)
        for _ in range(32):yield rand.getrandbits(width)
    def answer(status,value=None):
        return dict(status=status,estimate=value,checks=len(history),trace=list(history.items()),permission=None)
    try:
        anchor=next((x for x in candidates() if query(x)),None)
        if anchor is None:return answer('no anchor')
        def find(group,known=False):
            if not group:return 0
            if not known and query(anchor^group):return 0
            if group.bit_count()==1:return group
            left=sum(list(bits(group))[:group.bit_count()//2])
            found=find(left)
            # If no member of a rejected group is in its left half, the right half must be nonempty.
            return found|find(group^left,known=not found)
        presumed=(positive|negative) if mode=='guided' else (all_bits if mode=='scan' else 0)
        fixed=sum(b for b in bits(presumed) if not query(anchor^b))
        fixed|=find(all_bits^presumed)
        required=fixed&anchor
        forbidden=fixed&~anchor
        # Reject any reconstruction inconsistent with even one observed judgment.
        for plan,y in history.items():
            if y!=((required&plan)==required and (forbidden&plan)==0):return answer('inconsistent')
        return answer('conditional',(required,forbidden))
    except Unresolved as e:return answer(str(e))
