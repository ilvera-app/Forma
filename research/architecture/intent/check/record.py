"""Development record. Trusted inputs are external. No language interpretation or execution here."""
import hashlib,json

def key(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()

def proposals(prefix, reader):
    # The role of the event comes from the channel, not from its wording.
    return dict(unverified=reader(prefix['item'],prefix['message']),
                observation=prefix['observation'],committed=[],permission=None)

def source(channel,item,revision,text,annotation):
    return dict(channel=channel,item=item,revision=revision,text=text,annotation=annotation)

def bind(events):
    return [dict(ref=key(e),channel=e['channel']) for e in events]

def verify(refs,archive,item,revision,current):
    # Live manifest must be supplied independently of the saved proposal.
    if sorted(x['ref'] for x in refs)!=sorted(current):
        raise ValueError('incomplete or stale record')
    facts={}
    for link in refs:
        e=archive.get(link['ref'])
        if not e or key(e)!=link['ref'] or e['channel']!=link['channel']:
            raise ValueError('invalid attribution')
        if (e['item'],e['revision'])!=(item,revision):
            raise ValueError('different subject or revision')
        facts.setdefault(e['channel'],[]).append(e['annotation'])
    if set(facts)!={'human','observation','authority'}:
        raise ValueError('missing or unexpected evidence channel')
    # Human interpretations are supplied alternatives, including the empty goal.
    readings=facts['human'][0]
    if type(readings)!=list or not readings or len(facts['human'])!=1 or any(type(x)!=str for x in readings):
        raise ValueError('unresolved version of request')
    obs=facts['observation']
    auth=facts['authority']
    if not all(type(a)==bool for a in auth) or not all(x in ('support','oppose','missing') for x in obs):
        raise ValueError('unrecognized evidence')
    support='support' in obs
    conflict=support and 'oppose' in obs
    concern='disputed' if conflict else 'investigate' if support else 'none established'
    assigned=bool(readings[0]) and len(readings)==1
    return dict(item=item,revision=revision,human=readings,own=concern,
                clarify=len(readings)>1,write=False,
                diagnostic=all(auth) and (assigned or support),
                refs=refs)

def revise(refs,archive,prior,replacement):
    old=archive[prior]
    if (old['channel']!='human' or replacement['channel']!='human'
        or (old['item'],old['revision'])!=(replacement['item'],replacement['revision'])
        or replacement.get('supersedes')!=prior or not any(r['ref']==prior for r in refs)):
        raise ValueError('invalid correction')
    archive[key(replacement)]=replacement
    return [bind([replacement])[0] if r['ref']==prior else r for r in refs]

def outcome_estimate(experiences,project,attribute):
    # Illustrative Beta(1,1) frequency estimate. Only independently observed outcomes.
    known={}
    for e in experiences:
        if e['source']!='observed' or (e['project'],e['attribute'])!=(project,attribute):
            continue
        if type(e['failure'])!=bool or known.setdefault(e['episode'],e['failure'])!=e['failure']:
            raise ValueError('invalid or conflicting outcome')
    return (1+sum(known.values()))/(2+len(known))
