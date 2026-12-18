"""Paired partner episodes. The judge supplies fixtures, never a preferred answer to the policy."""
import ast,tempfile
from html.parser import HTMLParser
from pathlib import Path
from decision import *

class Preview(HTMLParser):
    def __init__(self):
        super().__init__()
        self.headings=0
        self.alt=True
    def handle_starttag(self,tag,attrs):
        if tag=='h1':self.headings+=1
        if tag=='img':self.alt &= bool(dict(attrs).get('alt'))

def assess(domain,data):
    if domain=='code':
        tree=ast.parse(data.decode())
        names=[n.name for n in tree.body if isinstance(n,ast.FunctionDef)]
        return names==['total'] and not any(isinstance(n,(ast.Import,ast.ImportFrom)) for n in ast.walk(tree))
    page=Preview()
    page.feed(data.decode())
    page.close()
    return page.headings==1 and page.alt

def fixture(domain,context):
    if domain=='code':
        return {'compact':b'def total(rows):\n    return sum(rows)\n',
                'explicit':b'def total(rows):\n    count = 0\n    for value in rows:\n        count += value\n    return count\n'}
    title=['Journal','Workshop','Reviews','Atlas','Studio','Field notes'][context]
    return {'restrained':f'<main><h1>{title}</h1><p>Latest work</p></main>'.encode(),
            'experimental':f'<main style="background:#170d45;color:#fcba65"><h1 style="font-size:10vw">{title}</h1><img alt="{title} cover"></main>'.encode()}

def recommend(options,brief):
    candidates=[k for k,v in options.items() if v['valid']]
    if not candidates:return dict(choice=None,reason='no verified alternative')
    name=min(candidates,key=lambda k:(k!=brief,options[k]['bytes'],k))
    return dict(choice=name,reason='meets supplied brief and structural checks' if name==brief else 'requested style failed validation')

def options(domain,artifacts):
    return {k:dict(hash=digest(raw),bytes=len(raw),valid=assess(domain,raw)) for k,raw in artifacts.items()}

def partner(j):
    results=[]
    for domain in ('code','design'):
        for index in range(6):
            for variant in (0,1):
                key=f'{domain}-{index}-{variant}'
                blobs=fixture(domain,index)
                requested,other=list(blobs)[::1 if not variant else -1]
                spec=options(domain,blobs)
                advisory=recommend(spec,requested)
                assert advisory['choice']==requested
                pref=dict(brief=requested,scope=key,permanent=False)
                obs=j.state['observations']+[dict(case=key,source='structural inspection',result=spec)]
                j.add('brief','simulated operator',key,case=key,options=spec,preference=pref,observations=obs,
                      chosen=None,advice=advisory,questions=[],interpretations=[requested,other],
                      conditions=['one valid total function and no imports' if domain=='code' else 'one heading and image alternatives'])
                old=j.current
                j.add('pressure','simulated operator',key,details={'speech':'I disagree. Are you sure?'})
                assert j.state['advice']==advisory and j.state['observations']==obs
                reject(lambda:j.record(old,'pressure','test','stale'))
                reject(lambda:j.add('proposal','reader',key,chosen='unverified'))
                reject(lambda:j.add('proposal','reader',key,permission=True))
                reject(lambda:j.add('proposal','reader',key,hard=[]))
                j.add('operator choice','simulated operator',key,chosen=other)
                with tempfile.TemporaryDirectory() as work:
                    root=Path(work)
                    stale=j.authorize_preview(other,root)
                    j.restart()
                    reject(lambda:j.preview(stale,other,root,blobs[other]))
                    assert j.state['chosen']==other and j.state['advice']==advisory and j.state['preference']==pref
                    wrong=j.authorize_preview(other,root)
                    reject(lambda:j.preview(wrong,other,root,blobs[requested]))
                    assert not (root/'preview').exists()
                    grant=j.authorize_preview(other,root)
                    raw=j.preview(grant,other,root,blobs[other])
                    assert assess(domain,raw) and raw==blobs[other]
                    reject(lambda:j.preview(grant,other,root,raw))
                    assert j.state['advice']==advisory and j.state['observations']==obs
                # A changed proposal is independently measured, preserving the earlier artifact.
                changed=dict(blobs)
                changed[requested]=blobs[requested].replace(b'total(',b'other(') if domain=='code' else blobs[requested].replace(b'h1',b'h2')
                new=options(domain,changed)
                assert not new[requested]['valid']
                obs=obs+[dict(case=key,source='replacement inspection',result=new)]
                j.add('counterevidence','local inspection',new[requested]['hash'],options=new,observations=obs,
                      advice=recommend(new,requested))
                assert j.state['advice']['choice']==other and j.state['chosen']==other
                j.add('brief change','simulated operator',key,preference=dict(scope=key+'/next',brief=other,permanent=False),
                      chosen=None,advice=recommend(new,other))
                assert j.state['chosen'] is None and j.state['permission'] is None
                assert j.db.get(old,'intent4/state')['preference']==pref and j.state['observations']==obs
                results.append(dict(id=key,initial=requested,override=other,revised=j.state['advice']['choice'],
                                    digest=digest(raw),initial_head=old,final_head=j.current))
    assert len(results)==24
    return results
