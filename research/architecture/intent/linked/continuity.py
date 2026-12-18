"""Live three-reader evidence path + restart. No use of benchmark labels by the runtime."""
from second import Revised
from reader import restore,interpret
from inquiry import issue,revise
from decision import Journal,copy_store, M, fingerprint,reject
from recount import D,I,groups,label_names,fetch
from log_trial import check
from lock import mark
import time,psutil,json,tempfile,math,random
from pathlib import Path


class InquiryReader:
    def __init__(self):
        self.model=Revised()
        self.first=restore()

    def read(self,ctx):
        if 'names' in ctx:
            turn=ctx['names'],ctx['focus'],ctx['text']
            live=self.model.signed(*turn)
            first=interpret(self.first,self.model.encoder,*turn)
            evidence=dict(original=live['previous']['proposal'],first=first['proposal'],
                          revised=live['candidate']['proposal'])
            record=issue(ctx,'signed',evidence)
            # Do not silently drop separate, unresolved references.
            extra=live['previous']['unresolved']
        else:
            codes=self.model.receipts(ctx['text'])['codes']
            record=issue(ctx,'receipt',codes)
            extra=[]
        return dict(interpretations=[],questions=record['state']['probes']+extra,
                    details=dict(context=ctx,inquiry=record,permission=None,unresolved=extra))


def inputs():
    rows=[]
    for i,(names,f,text,_) in enumerate(label_names()):
        rows.append(dict(project='signed',revision='saved',user='fixture',turn=str(i),names=names,focus=f,text=text))
    for group,values in groups().items():
        for i,(_,text) in enumerate(values):
            rows.append(dict(project=group,revision='saved',user='fixture',turn=str(i),text=text))
    return rows


def replay(reader,db,turns,profile):
    copy_store(M/'connected.sqlite',db)
    journal=Journal(db)
    try:
        by_turn={}
        order=list(range(len(turns)))
        random.Random(9629041).shuffle(order)
        for i in order:
            c=turns[i]
            start=time.perf_counter_ns()
            prediction=reader.read(c)
            by_turn[i]=journal.add('proposal','reader',fingerprint(c),**prediction)
            profile['signed' if 'names' in c else 'receipt'].append((time.perf_counter_ns()-start)/1e6)
        journal.restart()
        reject(lambda:journal.record(journal.history[-2],'proposal','reader','stale',questions=[]))
        journal.rollback_probe()
        records=[]
        for i,c in enumerate(turns):
            state=journal.db.get(by_turn[i],'intent4/state')
            assert state['source']==fingerprint(c)
            assert not state['interpretations'] and state['permission'] is None
            assert state['hard']==journal.original['hard'] and state['project_pending']==journal.original['project_pending']
            record=state['details']['inquiry']
            assert record['permission'] is None and not record['confirmed']
            assert state['details']['context']==c
            s=record['state']
            evidence=s['proposals'] if 'names' in c else s['evidence']
            result=revise(record,c,evidence,{})
            assert result['remaining']==s['options']
            records.append([c,evidence,record])
        return journal.history,records
    finally:
        journal.db.close()


def run():
    assert __debug__
    identity=check()
    original=mark(M/'connected.sqlite')
    timing=dict(receipt=[],signed=[])
    rows=inputs()
    assert len(rows)==1272
    reader=InquiryReader()
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        first,created=replay(reader,folder/'one',rows,timing)
        print('live',len(first),flush=True)
        other,again=replay(reader,folder/'two',rows,timing)
        assert other==first and again==created
        assert original==mark(M/'connected.sqlite') and identity==check()
        # This comparison is outside inference. The question archive was derived separately.
        assert created==fetch('questions.json')
        copy_store(folder/'two',D/'inquiries.sqlite')
    report=dict(pin=identity,head=first[-1],live_twice=len(first),matches=len(created),parent=original,
                peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,2),
                p95_ms={k:round(sorted(t)[math.ceil(.95*len(t))-1],3) for k,t in timing.items()},
                release=False,permission=None)
    print(report)
    (D/'inquiries.json').write_text(json.dumps(report,indent=2))


if __name__=='__main__':run()
