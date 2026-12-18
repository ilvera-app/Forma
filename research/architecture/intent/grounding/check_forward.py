"""Check chronology and file eligibility without loading current solution diffs."""
from data import *
import json,re
def main():
    db=reader()
    earlier=db.execute("""select repo,created_at::timestamp,problem_statement,patch from historical
        where instance_id not in (select instance_id from verified)""").fetchall()
    requests={k:(r,d,s) for k,r,d,s in db.execute('select instance_id,repo,created_at::timestamp,problem_statement from verified').fetchall()}
    db.close()
    from compare import lex
    index={}
    for repo,date,s,diff in earlier:
        sources=set()
        for line in diff.splitlines():
            if line.startswith('diff --git a/'):
                a,b=line[13:].split(' b/',1)
                sources.update([a,b])
        index.setdefault(repo,[]).append((date,lex(sanitize(s)),sources))
    for label in ('forward','fusion'):
        p=D/(label+'-predictions.json')
        report=json.loads((D/(label+'.json')).read_text())
        assert report['digest']==hashlib.sha256(p.read_bytes()).hexdigest()
        rows=json.loads(p.read_bytes())
        assert len(rows)==len(requests)==500 and {r['id'] for r in rows}==requests.keys()
        for row in rows:
            repo,date,s=requests[row['id']]
            request=lex(sanitize(s))
            candidates=[paths for stamp,body,paths in index[repo] if (date-stamp).days>=90 and body!=request]
            allpaths=set().union(*candidates)
            assert allpaths==set(row['available']) and len(candidates)==row['prior']
            assert all(len(p)==len(set(p))==min(5,len(allpaths)) and set(p)<=allpaths for p in row['predictions'].values())
        print(label,'500 candidate inventories and all suggestion paths verified against earlier diffs')
if __name__=='__main__':main()
