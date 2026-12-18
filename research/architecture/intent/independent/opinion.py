"""Lightweight comparison on supplied artifacts. No preference label or grade file needed for inference."""
import ast, io, re, json, hashlib, math, tokenize, keyword
from pathlib import Path
from collections import Counter
import numpy as np
from inputs import D,RAW,sha


def verify_model():
    required=['preference.py','model.json','raw/site-features.json','raw/unmarked.json']
    lock=json.loads((D/'locked.json').read_text())
    if not all(sha(D/key)==lock[key] for key in required):
        raise ValueError('changed model or evaluation features')


def operations():
    # Load only the original locked feature and scoring functions, avoiding a training
    # library dependency at inference. The dataset code strings are never imported.
    module=D/'preference.py'
    body=[n for n in ast.parse(module.read_text()).body if isinstance(n,ast.FunctionDef)
          and n.name in ('words','structural','vector','margin','code_signals')]
    lib={k:globals()[k] for k in ('ast','io','re','math','tokenize','keyword','Counter','np')}
    exec(compile(ast.Module(body=body,type_ignores=[]),str(module),'exec'),lib)
    return lib['structural'],lib['vector'],lib['margin'],lib['code_signals']


def key(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,allow_nan=False).encode()).hexdigest()


class Opinion:
    def __init__(self):
        verify_model()
        self.weights=json.loads((D/'model.json').read_text())
        self.model=sha(D/'model.json')
        self.structural,self.vector,self.margin,self.measured=operations()

    def compare(self,kind,left,right,brief):
        if kind=='code':
            a,b=[self.structural(program,brief) for program in (left,right)]
            weights=self.weights['code']
            axes=self.measured(a,b)
        elif kind=='visual':
            a,b=left,right
            if sorted(a)!=self.weights['visual_keys'] or sorted(a)!=sorted(b):
                raise ValueError('feature shape mismatch')
            weights=self.weights['style']
            axes=dict(craft=None,fit=None)
        else:
            raise ValueError('unsupported comparison')
        score=self.margin(weights,self.vector(a),self.vector(b))
        if not math.isfinite(score):raise ValueError('invalid score')
        return dict(model=self.model,kind=kind,inputs=key([brief,left,right]),scores=axes,
                    margin=float(score),liking=None if abs(score)<1e-10 else int(score<0),permission=None)


def items():
    # Features were measured from local markup before any scoring, without the votes.
    static={(r['task'],r['model']):r['features'] for r in json.loads((RAW/'site-features.json').read_text())}
    for r in json.loads((RAW/'unmarked.json').read_text()):
        if r['kind']=='visual':
            left,right=(static[r['project'],r[k]] for k in ('a','b'))
            brief=None
        else:
            left,right,brief=r['a'],r['b'],r['prompt']
        yield r['id'],r['kind'],left,right,brief


def record(observation,opinion,revision):
    if observation.get('status')!='complete':return None
    if observation.get('artifact')!=opinion['inputs'] or observation.get('revision')!=revision:
        raise ValueError('observations belong to another artifact or snapshot')
    if len(observation['runs'])!=3 or not observation['runs'][0]:raise ValueError('missing runs')
    if set(observation['runs'][0])!={'pass'}:raise ValueError('invalid reference')
    return dict(inputs=opinion['inputs'],revision=revision,outcomes=observation['runs'][1:],
                task=observation['task'],evidence=key(observation))


def select(opinion,evidence,revision,expected):
    """External evidence directory is trusted. This check prevents cross-use, not forgery by a trusted source."""
    selected=opinion['liking']
    if (evidence is None or opinion['kind']!='code' or evidence.get('revision')!=revision
        or evidence.get('inputs')!=opinion['inputs'] or key(evidence)!=expected):
        return dict(verdict='no current test evidence',selection=None,permission=None)
    runs=evidence['outcomes']
    if len(runs)!=2 or not all(runs) or len(runs[0])!=len(runs[1]) or any(set(r)-{'pass','fail'} for r in runs):
        return dict(verdict='incomplete',selection=None,permission=None)
    good=[i for i,r in enumerate(runs) if 'fail' not in r]
    if len(good)==1:selected=good[0]
    elif not good:selected=None
    return dict(verdict='published cases only',selection=selected,passing=good,permission=None)


def ground():
    import gzip
    # Bind by the original benchmark key and both exact programs, never by display position.
    locked=json.loads((D/'behavior-lock.json').read_text())
    src='raw/human-preference-alignment.jsonl.gz'
    if sha(D/src)!=locked[src]:raise ValueError('changed original tasks')
    originals={}
    for line in gzip.open(D/src):
        x=json.loads(line)
        originals[key(['program',x['task_id']])]=key([x['instruction'],*x['choices']])
    observations=json.loads((D/'expanded.json').read_text())
    index={}
    for obs in observations:
        uid=obs['id']
        if uid!=key(['program',obs['task']]) or uid in index:
            raise ValueError('invalid observation identity')
        index[uid]=dict(obs,artifact=originals[uid],revision=locked[src])
    return index


if __name__=='__main__':
    reader=Opinion()
    tested=ground()
    revision=sha(RAW/'human-preference-alignment.jsonl.gz')
    prior={r['id']:r for r in json.loads((D/'forecasts.json').read_text())}
    total=Counter()
    for uid,kind,a,b,brief in items():
        value=reader.compare(kind,a,b,brief)
        assert abs(value['margin']-prior[uid]['scores']['model'])<1.e-9
        total['exact']+=1
        e=record(tested.get(uid,{}),value,revision)
        result=select(value,e,revision,key(e))
        if e:
            assert select(value,e,'two',key(e))['selection'] is None
            assert select(value,dict(e,outcomes=[['pass'],['pass']]),revision,'changed')['selection'] is None
            assert select(dict(value,inputs='changed'),e,revision,key(e))['selection'] is None
            try:record(tested[uid],dict(value,inputs='changed'),revision)
            except ValueError:pass
            else:raise AssertionError('cross-assigned observation')
            total['verified_pairs']+=1
            q=result['selection']
            if q is not None:
                assert q in result['passing']
                total['selectable']+=1
                total['revised']+=int(q!=value['liking'])
            else:total['withheld_both_failed']+=1
        else:assert result['selection'] is None
        assert value['permission'] is None and result['permission'] is None
    print(total)
    (D/'opinion.json').write_text(json.dumps(total,indent=2))
