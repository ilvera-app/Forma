"""Source pointers and polarity are training annotations. No language rules at inference."""
from data import ROOT,words,unmark,random,torch,Encoder,lexicon,digest
import re
def training_links():
    r=random.Random(1352)
    pick=r.choice
    families=[(k,p) for k,sign,p in lexicon() if sign=='+']
    for i in range(2600):
        names=r.sample('Beacon Elmwood Mapleleaf Ridge Flintwood Arc Cedar Orbit Lark Lotus'.split(),3)
        f=r.randrange(3)
        a,b,c=r.sample(range(3),3)
        def explicit(t,task,negative=False):
            name=names[t]
            phrase=pick(task[1])
            if ' it' in phrase:phrase=phrase.replace(' it',' '+name)
            else:phrase=pick(['% for @','on @ %','% on @','for @, %','@: %']).replace('%',phrase).replace('@',name)
            if negative:phrase=pick(['do not ',"don't ",'please never ','you must not '])+phrase
            return phrase,([t],2 if negative else 1,None)
        tasks=r.sample(families,3)
        def prior(j,t):
            return explicit(t,tasks[j],r.random()<.14)
        parts=[]
        pattern=i%13
        s=pick([1,2])
        marker=pick(['<do> that','<repeat> it','<do> the same','<same> thing','<again>','<that> too','<likewise>','<repeat> the operation']) if s==1 else pick(['<skip> it','<omit> that',"don't <do> it",'do not <repeat> it','<skip> that','<avoid> doing that','<leave> that out','<no> such operation'])
        if pattern in (0,1,2,3,4,5):
            parts=[prior(0,a)]
            pointer=0
            if pattern==2:
                history=explicit(b,tasks[1])[0].replace('<','').replace('>','')
                parts[0]=('last month someone said "'+history+'". '+parts[0][0],parts[0][1])
        elif pattern in (6,7,8,9):
            parts=[prior(0,a),prior(1,b)]
            pointer=pick([0,1])
            ordinal=pick(['first','former','earlier','initial']) if pointer==0 else pick(['second','last','latter','later'])
            marker=pick(['<repeat> the @ one','<do> the @ task','<use> the @ operation','<same> as the @ one']) if s==1 else pick(['<skip> the @ one','<omit> the @ task','do not <do> the @ operation','<avoid> the @ one'])
            marker=marker.replace('@',ordinal)
        elif pattern in (10,11):
            parts=[] if pattern==10 else [prior(0,a),prior(1,b)]
            pointer=-1
        else:
            parts=[prior(0,a),prior(1,b),prior(2,c)]
            pointer=None
        if pointer is not None:
            link=pick(['% for @','on @, %','% on @','for @ %','@: %','please % with @']).replace('%',marker).replace('@',names[c])
            parts.append((link,([c],s,pointer)))
        separator=pick(['. ',' but ','. then ', ', and ','; ', ', ',' and then '])
        yield names,f,separator.join(p[0] for p in parts),[p[1] for p in parts]
        if i%4==0:
            past=parts[-1][0].replace('<','').replace('>','')
            yield names,f,pick(['the old instruction read: ','a teammate once said ','we used to say '])+'"'+past+'"',[]

def main():
    examples=list(training_links())
    tokens=[unmark(ex[2])[0] for ex in examples]
    assert all(len(unmark(ex[2])[1])==len(ex[3]) for ex in examples)
    v=Encoder().embed(tokens)
    torch.save((digest(ROOT/'link_examples.py'),v),ROOT/'link-features.tmp')
    print(len(v),'training vectors')
if __name__=='__main__':main()
