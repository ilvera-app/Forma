"""Supplied adapter for the historical single-save evidence format."""
import re
from store import digest, encode

roles=['requester','document','submission','content','revision']
def observed(e,request):
    # Supplied adapter for the archived exact SQL format, never the saved verdict.
    query=e.get('sql','')
    parts=dict(re.findall(r"(author_id|post_id|submission|digest) = '?([a-z0-9]+)'?",query))
    row=e.get('record')
    raw=[parts.get(k) for k in ['author_id','post_id','submission','digest']]
    raw.append(e['response'].removeprefix('Saved revision ') if e['status']==200 else None)
    artifacts=[e['hash'],digest(encode(e))]
    out={}
    for i,role in enumerate(roles):
        result='unknown' if raw[i] is None or row is None else 'supported' if (
            str(request[i])==raw[i] and row[i]==request[i] and (i!=0 or e['actor']==request[i])) else 'contradicted'
        out['evidence/'+role]=dict(state=result,artifacts=artifacts,origin=e['source'])
    return out

