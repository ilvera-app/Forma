"""Assisted native Git regression. Fit on unrelated domain questions. No question rules."""
from data import ROOT,Encoder,torch,words,sys,json
from sklearn.svm import LinearSVC
from sklearn.feature_extraction.text import TfidfVectorizer
from pathlib import Path
import tempfile,random,numpy as np
from collections import Counter
G=ROOT.parent/'goals'
sys.path.insert(0,str(G))
import project,policy

def extra():
    for obj,v in [('proposal','filed'),('package','dispatched'),('image','uploaded'),('claim','registered')]:
        for label,lines in {
        'clarify':['Was the @ %?','Can we call this @ complete?','Look up the @ for me.',
          'I have a question about this @. Did it go through?','I am unsure whether to count my @ or all of them.',
          'Was the @ % successfully?','Did we get this @?','Is this @ in the archive?',
          'Do we need to care about the timestamp for my @?','Can you confirm the @?','Could you check this @?',
          'Has the @ been % already?','I have not decided if my name is required for the @.'],
        'personal':['Did I personally file this @?','Am I credited for the @?','Has the @ been % in my name?',
           'Is that @ mine?','I want my name on the @, regardless of the hour.',
           'Was I the one who % this @?','Even if the @ is late, is it my own?',
           'I need to know if I % this @ myself.','Check if this @ has my ID.',
           'Did another person file the @ instead of me?','Does the @ say that I % it?',
           'Who % this @, was it me?','Do I appear as the originator of the @?'],
        'shared':['Did anyone file this @?','Did somebody else or I submit the @? Either works.',
           'All accounts count for this @.','Has any member of staff % the @?',
           'I only want to know if somebody % this @.','Check for the @ across all accounts.',
           'Is the @ there no matter whose it is?','Any person can have % this @.',
           'It is fine if a coworker % the @.','The @ may come from someone else.',
           'Can you find the @ without filtering on identity?','I am happy with an @ from anybody.',
           'It makes no difference to me who % the @.'],
        'timed':['Is my @ % at the specified time?','Was this @ % by me at that second?',
           'Check that my @ matches the date on my slip.','Did I log my @ at the requested moment?',
           'I need my @ at precisely that instant.','Was it me who % this @ right then?',
           'Was my @ on time to the exact second?','My identity and the time must both match the @.',
           'Check the @ time together with my name.','When I % this @ was it exactly then?',
           'Does my @ show the listed timestamp?','Check my @ against the original date and time.',
           'I need my name and that particular moment for the @.']}.items():
            for s in lines:yield label,s.replace('@',obj).replace('%',v)

def grade(guess,labels,qs,card,windows,mapping,truth):
    c=Counter(exact=0,ambiguous=0,correct=0,false=0,possible=0)
    mistakes=[]
    for q,g,y in zip(qs,guess,labels,strict=True):
        if g==y:c['ambiguous' if y=='clarify' else 'exact']+=1
        if g!=y:mistakes.append([q,str(g),y])
        for w in windows:
            got=policy.decide(g,mapping,card,w)
            candidates=[oid for oid in w if y!='clarify' and all(card[k]==truth[oid][k] for k in ['reference','file','body'])
                and (y=='shared' or card['person']==truth[oid]['person']) and (y!='timed' or card['instant']==truth[oid]['instant'])]
            want=candidates[0] if len(candidates)==1 else None
            if want:c['possible']+=1
            if got:c['correct' if got==want else 'false']+=1
    return dict(counts=dict(c),errors=mistakes,guesses=list(guess))

def main():
    def lines(name):return [z.split('|',1) for z in (G/name).read_text().splitlines()]
    orig=lines('training.txt')
    tr=orig+list(extra())
    labels,qs=zip(*lines('questions.txt'))
    assert not {tuple(words(t)) for _,t in tr}&{tuple(words(t)) for t in qs}
    texts=[x for _,x in tr]+list(qs)
    enc=Encoder()
    vectors=enc.embed([words(s) for s in texts])
    X=torch.nn.functional.normalize(torch.stack([v[:,1].float().mean(0) for v in vectors])).numpy()
    out={}
    for name,n in [('original',len(orig)),('matched',len(tr)),('shuffled',len(tr))]:
        y=[k for k,_ in tr[:n]]
        if name=='shuffled':random.Random(4407).shuffle(y)
        clf=LinearSVC(C=2,random_state=4407).fit(X[:n],y)
        scores=clf.decision_function(X[len(tr):])
        out[name]=clf.classes_[scores.argmax(1)]
        if name=='matched':
            alt=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)
            z=alt.fit_transform(texts[:n])
            linear=LinearSVC(C=2,random_state=4407).fit(z,y)
            s2=linear.decision_function(alt.transform(qs))
            assert list(linear.classes_)==list(clf.classes_)
            combined=scores+s2
            ranked=combined.argsort(1)
            out['combined']=clf.classes_[ranked[:,-1]]
            out['guarded']=[clf.classes_[r[-1]] if s[r[-1]]-s[r[-2]]>=.5 else 'clarify' for s,r in zip(combined,ranked)]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        cal,card,ids=project.create(root)
        rows=project.read(root,ids)
        binding=policy.bind([(x,rows[ids[i]]) for i,x in enumerate(cal)])
        windows=[{ids[i]:rows[ids[i]] for i in seq} for seq in [[6],[9],[10],[8],[11],[7],[6,12]]]
        official={oid:project.native(root,oid) for w in windows for oid in w}
        results={k:grade(p,labels,qs,card,windows,binding,official) for k,p in out.items()}
        for k,r in results.items():print(k,r['counts'])
        (ROOT/'receipts.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':main()
