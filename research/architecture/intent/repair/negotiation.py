"""Additional task contrast, anchored to training domains. No task labels as input."""
from scope import *
from data import digest

def variations():
    for obj,v in [('proposal','filed'),('package','dispatched'),('image','uploaded'),('claim','registered')]:
        for label,lines in {
        'clarify':['Can I call it a success?','I am about to report the @ as complete. Is that OK?',
        'Can I tell them the @ is all set?', 'Do I get to say it is finished?',
        'They wrote "my @". Who is that supposed to be?', 'Which user do we need to look at for this @?',
        'The log mentions my account. Do I have to be the one who % the @?',
        'What is needed here, just the @ or the time too?', 'Does it have to be from me?',
        'They want an answer about the @. I do not know which account to check.'],
        'personal':['The clock was wrong. Was it my @ anyway?', 'Even with a bad date, did I submit the @?',
        'Disregard timing, I want my identity verified on this @.', 'It can be any time as long as it was me.',
        'Ignore when the @ was %, it only matters if I did it.', 'It might be a different date. Is the @ mine?',
        'Is the @ assigned to me?', 'I am checking whether I own that @.',
        'Can I tell them that I personally % this @?', 'Was my own account responsible for the @?'],
        'shared':['I could use a @ from a different person too.','Either you or I can send the @. Was it %?',
        'Whatever the time or identity, did someone submit the @?', 'Any user is acceptable.',
        'Anyone in this department can have % the @.', 'Please look beyond my own records for this @.',
        'There is no need to identify the person for this @.', 'A @ from somebody else would also work.',
        'Find a @ by any one of us.', 'I just need a @ from one of the accounts.'],
        'timed':['I care about both when and whether I % the @.', 'I am looking for my @ from exactly that time.',
        'Did I submit the @ at the matching instant?', 'Please verify my @ down to the second.',
        'The @ has to be mine at the precise time recorded.', 'Timing matters for my @. Does it match?',
        'Can I tell them I % the @ at exactly the given time?', 'Was the @ mine at that moment?',
        'Check the exact timestamp and my identity.', 'Did I send that @ at the time I gave?']}.items():
            for s in lines:yield label,s.replace('@',obj).replace('%',v)

def run():
    old=[s.split('|',1) for s in (G/'training.txt').read_text().splitlines()]+list(extra())
    added=list(dict.fromkeys(variations()))
    tests=[s.split('|',1) for f in [G/'questions.txt',ROOT/'questions.txt'] for s in f.read_text().splitlines()]
    truth,texts=zip(*tests)
    assert len(set(texts))==160 and not {tuple(words(t)) for k,t in old+added}&{tuple(words(t)) for t in texts}
    assert Counter(truth[80:])==dict.fromkeys(['personal','timed','shared','clarify'],20)
    enc=Encoder()
    vectors=enc.embed([words(s) for _,s in old+added]+list(map(words,texts)))
    result={}
    for name,tr,vec in [('first',old,vectors[:len(old)]+vectors[-160:]),('contrast',old+added,vectors)]:
        pred=scope(tr,texts,vec)
        for k in ['average','agreement']:result[name+' '+k]=pred[k]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        cal,card,ids=project.create(root)
        rows=project.read(root,ids)
        binding=policy.bind([(x,rows[ids[i]]) for i,x in enumerate(cal)])
        windows=[{ids[i]:rows[ids[i]] for i in seq} for seq in [[6],[9],[10],[8],[11],[7],[6,12]]]
        official={oid:project.native(root,oid) for w in windows for oid in w}
        results={}
        for name,guess in result.items():
            for cohort,sl in [('git',slice(80)),('publication language only',slice(80,None))]:
                out=grade(guess[sl],truth[sl],texts[sl],card,windows,binding,official)
                results[name+' '+cohort]=out
                print(name,cohort,out['counts'])
        (ROOT/'negotiation.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':run()
