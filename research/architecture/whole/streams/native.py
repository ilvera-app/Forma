"""Independent receiver and grader. Never imported by the learner or its blind experiment."""
from interfaces import *
from array import array
from collections import Counter
import psutil

def files(name):
    return RAW/(name+'-transitions.u32'),RAW/(name+'-end.bits'),RAW/(name+'-visits.bin')
def record(name):return D/('source-'+name+'.json')
def spec():
    return dict(library=versions(),files={k:sha(D/k)for k in ('native.py','interfaces.py','protocol.md')})
def permission(name):
    if name in DEV:return
    if name not in HELD+LIMIT:raise ValueError('unknown subject')
    from seal import check_blind
    check_blind()
def verify(name):
    item=load(record(name))
    assert item['config']==spec()
    if item['status']=='closed':
        assert item['hashes']=={q.name:sha(q)for q in files(name)}
    return item

def visit(name,limit):
    maker=codecs.getincrementaldecoder(name)
    ask=membership(name)
    states=[];representatives=[];number={}
    ended=bytearray()
    headers=Counter()
    witnesses={}
    stamp=hashlib.sha256()
    start=time.perf_counter();cpu=time.process_time()
    targets=files(name)
    paths=[v.with_suffix('.partial')for v in targets]
    def identify(state,access):
        if state is not None:
            require(type(state)is tuple and len(state)==2 and type(state[0])is bytes and type(state[1])is int,'unsupported state type')
        if state in number:return number[state]
        if len(states)>=limit:raise OverflowError('unclosed')
        if len(access)>65535:raise OverflowError('long access')
        index=len(states)
        number[state]=index
        states.append(state);representatives.append(access)
        stamp.update(len(access).to_bytes(2,'little')+access)
        if state is None:stamp.update(b'E')
        else:
            buf,extra=state
            stamp.update(b'S'+len(buf).to_bytes(4,'little')+buf+str(extra).encode('ascii')+b';')
        return index
    def arrive(word):
        stream=maker('strict')
        try:
            for j in word:stream.decode(CHARS[j],False)
        except UnicodeError:return None
        return stream.getstate()
    def finish(state):
        if state is None:return False
        stream=maker('strict')
        stream.setstate(state)
        require(stream.getstate()==state,'unrestorable state')
        try:stream.decode(b'',True)
        except UnicodeError:return False
        return True
    def independent(word,final):
        headers['terminal_probes']+=1
        require(ask(word)==final,'inconsistent terminal behavior')
        if original(name,word)!=final:
            headers['different_direct']+=1
            if 'direct'not in witnesses:witnesses['direct']=word.hex()
    identify(maker('strict').getstate(),b'')
    require(sys.byteorder=='little' and array('I').itemsize==4,'expected U32')
    status='closed';why=None
    with paths[0].open('wb')as graph,paths[2].open('wb')as visits:
        try:
            for i,state in enumerate(states):
                prefix=representatives[i]
                require(arrive(prefix)==state,'access history did not restore state')
                final=finish(state)
                independent(prefix,final)
                ended.append(int(final))
                visits.write(len(prefix).to_bytes(2,'little')+prefix)
                if state is None:
                    graph.write(array('I',[i]*256).tobytes())
                    headers['terminal_sink']+=1
                    continue
                tos=array('I')
                for symbol,b in enumerate(CHARS):
                    # Restore into a fresh object. No persistent state can bleed between queries.
                    stream=maker('strict')
                    stream.setstate(state)
                    try:
                        stream.decode(b,False)
                        new=stream.getstate()
                    except UnicodeError:new=None
                    loc=number.get(new)
                    if loc is None:loc=identify(new,prefix+b)
                    tos.append(loc)
                    # Verify every representative from scratch and one additional outgoing history
                    # per state. Larger correctness claims remain conditional on full restoration.
                    if symbol==(i*151+71)%256:
                        require(arrive(prefix+b)==new,'history changed the same successor')
                        independent(prefix+b,finish(new))
                        headers['alternate_histories']+=1
                graph.write(tos.tobytes())
                headers['transition_calls']+=len(tos)
                if i%16384==0:print(name,i,len(states),round(time.perf_counter()-start,1),flush=True)
        except (OverflowError,ValueError)as e:
            status='withhold';why=str(e)
    hashes={}
    if status=='closed':
        assert len(ended)==len(states) and paths[0].stat().st_size==1024*len(states)
        paths[1].write_bytes(ended)
        for src,dest in zip(paths,targets):
            if dest.exists():
                require(sha(src)==sha(dest),'changed native behavior')
                src.unlink()
            else:src.replace(dest)
            hashes[dest.name]=sha(dest)
    else:
        for tmp in paths:
            if tmp.exists():tmp.unlink()
    return dict(subject=name,cap=limit,state_entries=len(states),evaluated=len(ended),longest=max(map(len,representatives)),
           receipt=stamp.hexdigest(),status=status,reason=why,checks=headers,witnesses=witnesses,hashes=hashes,
           seconds=time.perf_counter()-start,cpu=time.process_time()-cpu,peak_mib=psutil.Process().memory_info().peak_wset/2**20)
def execute(name):
    permission(name)
    if record(name).exists():return verify(name)
    src=spec()
    x=visit(name,4096 if name in LIMIT else 300000)
    assert src==spec()
    put(record(name),dict(config=src,**x))
    print(name,x['status'],x['state_entries'],x['checks'],round(x['seconds'],3),flush=True)
    return verify(name)
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]
    cases={'dev':DEV,'test':HELD+LIMIT}
    for arg in sys.argv[1:]:
        for name in cases.get(arg,(arg,)):execute(name)
