"""Only unique, fully supported receipts may be proposed. No permission is granted."""
def bind(examples):
    if not examples:return {}
    roles=set.intersection(*(set(src) for src,_ in examples))
    columns=set.intersection(*(set(dst) for _,dst in examples))
    result={}
    for role in roles:
        expected=[src[role] for src,_ in examples]
        if None in expected or len(set(expected))<2:continue
        matches=[col for col in columns if [dst[col] for _,dst in examples]==expected]
        if len(matches)==1:result[role]=matches[0]
    return {k:v for k,v in result.items() if list(result.values()).count(v)==1}

def match(required,binding,card,observations):
    if not required or not observations:return None
    if any(k not in binding or card.get(k) is None for k in required):return None
    if len(set(binding[k] for k in required))!=len(required):return None
    possible=[]
    for ident,row in observations.items():
        values=[(row.get(binding[k]),card[k]) for k in required]
        if any(v is not None and v!=expected for v,expected in values):continue
        possible.append((ident,all(v is not None for v,_ in values)))
    if len(possible)==1 and possible[0][1]:return possible[0][0]
    return None

def assess(goal,bindings,card,windows,requirements):
    return [match(requirements.get(goal),bindings,card,w) for w in windows]
