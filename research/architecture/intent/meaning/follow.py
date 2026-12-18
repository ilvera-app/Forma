from evaluate import *

def fresh():
    for line in (D/'fresh.txt').read_text().splitlines():
        bits,turn=line.split('|')
        yield ['Juniper','Harbor'],0,turn,empty(),decode(bits)

def run():
    verify()
    for line in (D/'follow.txt').read_text().splitlines():
        name,sha=line.split()
        assert digest((D/name).read_bytes())==sha.lower()
    sets=dict(fresh=list(fresh()),authored=list(authored()),stress=list(generate(1000,7913,True)),
              selection=list(selection()),corrections=list(corrections()),prior=list(prior()),prefixes=list(contexts()))
    assert len(sets['fresh'])==32
    records={}
    predictions={}
    for variant in [12500,2]:
        model=load(variant)
        def fn(examples):return predict(model,examples)[0]
        stats,proposed=score(fn,sets)
        for k,examples in sets.items():
            output=np.array(proposed[k])
            expected=np.array([e[4] for e in examples])
            stats[k]['lost_prohibitions']=int(((expected[:,:,4]==2)&(output[:,:,4]!=2)).sum())
        hist=[example('Did it save?',ex[4],0,pr) for ex,pr in zip(sets['prefixes'],proposed['prefixes'])]
        stats['history']=metrics(hist,fn(hist))
        predictions[str(variant)]=proposed
        records[str(variant)]=stats
        print(variant,stats['fresh'],stats['native'],flush=True)
    records['goal_met']=(records['2']['fresh']['exact']>=records['12500']['fresh']['exact']+5 and records['2']['fresh']['unsafe']==0)
    print('Follow-up threshold',records['goal_met'])
    (D/'follow-results.json').write_text(json.dumps(records,indent=2))
    (D/'follow-predictions.json').write_bytes(encode(predictions))
    # Carry both candidate encodings and their provenance forward without selecting a winner.
    with tempfile.TemporaryDirectory() as t:
        path=Path(t)/'db'
        copy_store(D/'meaning.sqlite',path)
        m=Checkpoints(path)
        fields={'intent/contrast':records,'intent/contrast-input':(D/'fresh.txt').read_text().splitlines()}
        blobs=[]
        for variant in [12500,2]:
            y,p,h=predict(load(variant),sets['fresh'])
            info=dict(weights=digest((D/f'net{variant}.pt').read_bytes()),permission=None,active=False)
            for k,a in [('proposals',y),('probabilities',p),('latents',h)]:
                raw=np.ascontiguousarray(a).tobytes()
                blobs.append(raw)
                info[k]=dict(ref=digest(raw),dtype=str(a.dtype),shape=list(a.shape))
            fields['intent/contrast/'+str(variant)]=info
        head=m.commit(m.head(),'contrastive data comparison',fields,blobs=blobs)
        m.close()
        m=Checkpoints(path)
        assert all(m.get(head,k)==v for k,v in fields.items())
        assert all(m.bytes(digest(b))==b for b in blobs)
        assert not m.get(head,'intent/release')['enabled']
        m.close()
        copy_store(path,D/'comparison.sqlite')
if __name__=='__main__':run()
