"""One-way grading. The model receives only encoder features in shuffled order."""
from responsibility import *
from receipts import policy,project,grade
from data import digest
from collections import Counter
import tar_trial as tar
import verified2,tempfile
D=ROOT
def evaluate(axis=False):
    fit_examples,reader,tag=trainset,predict,''
    if axis:
        from claimgroups import paired_scopes,proposals
        fit_examples,reader,tag=paired_scopes,proposals,'axes-'
    files=[G/'questions.txt',ROOT/'questions.txt',ROOT/'archive2.txt']
    data=[s.split('|',1) for f in files for s in f.read_text(encoding='utf8').splitlines()]
    labels,texts=zip(*data)
    assert len(set(texts))==240 and all(Counter(labels[i:i+80])==dict.fromkeys(LABEL,20) for i in range(0,240,80))
    assert not {tuple(words(t)) for _,t in fit_examples()}&{tuple(words(t)) for t in texts}
    order=list(range(240))
    random.Random(48715).shuffle(order)
    enc=Encoder()
    vectors=enc.embed([words(texts[i]) for i in order])
    guesses=reader(vectors)
    predictions={name:[seq[order.index(i)] for i in range(240)] for name,seq in guesses.items()}
    path=D/(tag+'predictions2.json')
    path.write_text(json.dumps(predictions))
    sha=digest(path)
    results={}
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        cal,card,ids=project.create(root)
        rows=project.read(root,ids)
        pairs=[(x,rows[ids[i]]) for i,x in enumerate(cal)]
        binding=verified2.bind(pairs)
        assert set(binding)==set(card)
        windows=[{ids[i]:rows[ids[i]] for i in seq} for seq in [[6],[9],[10],[8],[11],[7],[6,12]]]
        official={oid:project.native(root,oid) for w in windows for oid in w}
        for name,guess in json.loads(path.read_text()).items():
            for i,group in ((0,'git'),(80,'publication'),(160,'archive')):
                y=labels[i:i+80]
                g=guess[i:i+80]
                if i<160:
                    scores=grade(g,y,texts[i:i+80],card,windows,binding,official)['counts']
                    assert all(verified2.assess(k,binding,card,windows,policy.requirements)==
                         [policy.decide(k,binding,card,w) for w in windows] for k in LABEL)
                else:
                    archive=root/'example.tar'
                    save=D/('tar-'+name+'.json')
                    archive_card,count=tar.exercise(archive,g,policy.requirements,save)
                    scores=tar.grade(archive,archive_card,y,g,save)
                    print(count,'incomplete/tied checks')
                print(name,group,scores,flush=True)
                results[name+' '+group]=dict(counts=scores,errors=[[q,a,b] for q,a,b in zip(texts[i:i+80],y,g) if a!=b])
        assert sha==digest(path)
    (D/(tag+'round2-scope.json')).write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':
    import sys
    evaluate('--axes' in sys.argv)
