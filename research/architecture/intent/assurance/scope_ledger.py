"""Keep a conditional evidence record separate from model-selected scope and authority."""
import hashlib,json
from collections import defaultdict
def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def assess(fields,binding,card,observed):
    if (not fields or any(f not in binding or card.get(f) is None for f in fields)
        or len(set(binding[k] for k in fields))!=len(fields)):
        return dict(state='unsupported',known=[],possible=[],missing={})
    known=[]
    possible=[]
    absent={}
    for identifier,row in observed.items():
        missing=[]
        for f in fields:
            value=row.get(binding[f])
            if value is None:missing.append(f)
            elif value!=card[f]:break
        else:
            if missing:
                possible.append(identifier)
                absent[identifier]=sorted(missing)
            else:known.append(identifier)
    # "duplicate" and "absent" apply to this supplied window only.
    if len(known)>1:state='duplicate'
    elif possible:state='incomplete'
    elif known:state='unique'
    else:state='absent'
    return dict(state=state,known=sorted(known),possible=sorted(possible),missing=absent)

def evidence(context,scope_definitions,binding,card,rows):
    if not all(context.get(k) for k in ('project','revision','turn','user')):raise ValueError('incomplete scope')
    alternatives={}
    partitions=defaultdict(list)
    for name,fields in scope_definitions.items():
        result=assess(fields,binding,card,rows)
        alternatives[name]=result
        # Separate unsupported paths rather than calling lack of evidence agreement.
        group=(result['state'],tuple(result['known']),tuple(result['possible']),
               name if result['state'] in ('unsupported','incomplete') else None)
        partitions[group].append(name)
    return dict(evidence=digest([context,scope_definitions,binding,card,rows]),alternatives=alternatives,
                groups=list(partitions.values()),scope_can_change_answer=len(partitions)>1,
                confirmed=None,permission=None)

class Review:
    """Local operator harness. Only the trusted caller may issue one-turn test selections."""
    def __init__(self):
        self.pending={}
    def select(self,snapshot,scope):
        if scope not in snapshot['alternatives']:raise ValueError('unsupported selection')
        ticket=object()
        self.pending[ticket]=(digest(snapshot),scope)
        return ticket
    def resolve(self,snapshot,context,scope_definitions,binding,card,rows,*,ticket=None):
        if type(ticket) is not object:return None
        grant=self.pending.pop(ticket,None)
        if grant is None:return None
        current=evidence(context,scope_definitions,binding,card,rows)
        if current!=snapshot or grant[0]!=digest(current):return None
        result=current['alternatives'][grant[1]]
        return result['known'][0] if result['state']=='unique' else None

def restriction_review(record):
    # Proposals are never human requirements. Preserve evidence even when a vote loses.
    candidates=defaultdict(list)
    for label,edges in [('reader',record['previous']),('event',record['direct_witnesses']),
                        ('restriction',record['independent']),('verifier',record['verifier'])]:
        for edge in edges:
            if '!' in edge and (label!='verifier' or any(e['edge']==edge for e in record['secondary_evidence'])):
                candidates[edge].append(label)
    positives={e for e in record['previous'] if '!' not in e}
    review=[dict(edge=e,channels=v,disputed=e.replace('!','') in positives) for e,v in sorted(candidates.items())]
    return dict(candidate_restrictions=review,proposal=record['candidate'],unresolved=record['open'],
                opposite_requests=sorted(x['edge'].replace('!','') for x in review if x['disputed']),
                confirmed=[],authorized=[],permission=None)
