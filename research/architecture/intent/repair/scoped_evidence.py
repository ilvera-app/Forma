"""Keep conditional evidence distinct from a positive answer to an unresolved question."""
import json,sys,tempfile
from pathlib import Path
import tar_trial as tar
from verified2 import match,bind
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'goals'))
import policy

def alternatives(requirements,bindings,card,window,proposed):
    outcomes={g:match(fields,bindings,card,window) for g,fields in requirements.items()}
    return dict(model_proposal=proposed,conditional_unique_ids=outcomes,
                differs_by_scope=len(set(outcomes.values()))>1,confirmed=None,permission=None)

def test():
    # The archive fixture has no independent confirmation of the model's interpretation.
    # This layer never resolves a human ambiguity from a model vote.
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/'choice.tar'
        cal,card=tar.write(path)
        view=tar.view(path)
        binding=bind([(c,view[str(i)]) for i,c in enumerate(cal)])
        windows=tar.windows(view)
        guesses=json.loads((D/'predictions2.json').read_text())['mean'][160:]
        records=[[alternatives(policy.requirements,binding,card,w,g) for w in windows] for g in guesses]
        save=D/'conditional2.json'
        save.write_text(json.dumps(records))
        actual=tar.windows(tar.native(path))
        changed=0
        for seq in json.loads(save.read_text()):
            for row,truth in zip(seq,actual,strict=True):
                assert row['permission'] is None and row['confirmed'] is None
                changed+=int(row['differs_by_scope'])
                for g,answer in row['conditional_unique_ids'].items():
                    hits=[]
                    for i,x in truth.items():
                        if x['file']!=card['file'] or x['reference']!=card['reference'] or x['body']!=card['body']:continue
                        if g!='shared' and x['person']!=card['person']:continue
                        if g=='timed' and x['instant']!=card['instant']:continue
                        hits.append(i)
                    assert answer==(hits[0] if len(hits)==1 else None)
        assert changed==160 and len(records)==80
        print(len(records),'questions, seven windows each,',changed,'depend on scope. No unconditional answers.')
if __name__=='__main__':test()
