"""Offline replay of a ranked suggestion, with source content rechecked against Git."""
from acquire import *
import argparse
def lookup(key,method='source'):
    sys.path.insert(0,str(D.parents[2]/'memory'))
    from checkpoint import Checkpoints
    m=Checkpoints(D/'current.sqlite')
    try:
        record=m.get(m.head(),'intent/localize/'+key)
    finally:m.close()
    r=record['proposal']
    assert not record['active'] and record['permission'] is None
    tree={parts[1].decode('utf8','surrogateescape'):parts[0].split()[2].decode()
          for line in git(r['repo'],'ls-tree','-rz','--full-tree',r['commit']).split(b'\0') if line
          for parts in [line.split(b'\t',1)]}
    found=[]
    for path,oid,score in r['predictions'][method][:5]:
        assert tree[path]==oid
        data=git(r['repo'],'cat-file','blob',oid)
        raw=b'blob '+str(len(data)).encode()+b'\0'+data
        assert hashlib.sha1(raw).hexdigest()==oid
        found.append(dict(path=path,object=oid,bytes=len(data)))
    return dict(project=r['repo'],base=r['commit'],candidates=found,permission=None)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('key')
    parser.add_argument('--method',choices=['source','recent','bm25','path','history'],default='source')
    args=parser.parse_args()
    print(json.dumps(lookup(args.key,args.method),indent=2))
