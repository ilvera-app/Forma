"""Generate controlled training episodes, independently of all trial files."""
from pathlib import Path
import random,re
D=Path(__file__).resolve().parent
ACTIONS=('edit','test','speed','design','translate','restart','print','backup','install','build','summarize','docs')
# Shared effects. The angle brackets annotate the witness token at training time only.
VERBS={
'edit':['<revise> %','<change> %','<update> %','<patch> %','<edit> %','<modify> %','<touch> %'],
'test':['<test> %','run the <tests> for %','run the <suite> on %','check % for <bugs>'],
'speed':['<benchmark> %','<profile> %','measure the <latency> of %','check the <speed> of %'],
'design':['review the <layout> of %','check the <design> of %','inspect the <colors> of %'],
'translate':['<localize> %','<translate> %','switch the <language> of %'],
'restart':['<reboot> %','<restart> %','<relaunch> %'],
'print':['<print> %','make a <printout> of %'],
'backup':['back % <up>','take a <snapshot> of %','make a <backup> of %','<archive> %'],
'install':['<install> %','run the <installer> for %'],
'build':['<compile> %','<build> %','invoke the <compiler> on %'],
'summarize':['<summarize> %','write a <summary> of %','<recap> %'],
'docs':['<document> %','write <documentation> for %']}
PRESERVE={
'edit':['leave % <alone>','keep % <untouched>','leave % <unchanged>','% stays <read-only>',
        'keep % <intact>','leave % the <same>','preserve % just as it <is>',
        'I want % kept the <way> I found it','% must be left <exactly> as before',
        'no <edits> to %','hands <off> %','no <changes> for %','keep % as it <was>',
        '% is out of <bounds>','nothing in % may be <modified>'],
'translate':["retain the original <language> of %","keep % in its current <language>",
             "preserve %'s <locale>","the <language> on % must remain unchanged",
             'leave the <translation> of % as it is'],
'restart':['keep % <running> continuously','leave % <online>','% needs uninterrupted <uptime>',
           'keep the process for % <alive>','% must remain <running>','let % continue to <run>'],
'print':['no <printing> for %','no paper <copies> of %'],
'backup':['no <backup> of %','no <snapshots> for %'],
'test':['no <tests> on %','leave % out of the <suite>'],
'speed':['no <timings> for %','exclude % from <benchmarking>'],
'design':['no <visual> review of %','skip the <layout> of %'],
'install':['leave % <uninstalled>','no <installation> of %']}

def examples():
    rng=random.Random(92127)
    pick=rng.choice
    def clause(key,target,kind):
        if kind=='retain':
            return pick(PRESERVE[key]).replace('%',target)
        phrase=pick(VERBS[key]).replace('%',target)
        if kind=='ban':
            return pick(["don't ","do not ","never ","under no circumstances ","nobody is to ",
                         "no team member may ","no one can ","don't ever ","please don't ",
                         "you must not ","skip the request to ","avoid having to ","do not let anyone "])+phrase
        return pick(['','also ','can you ','please ','I need you to ','now ','go ahead and '])+phrase
    for i in range(3300):
        names=rng.sample('Haven Oak Grove Acorn Mint Olive Beacon Summit Timber Fern'.split(),3)
        f=rng.randrange(3)
        a,b,c=rng.sample(range(3),3)
        if i%4==0:a,b,c=f,(f+1)%3,(f+2)%3
        target=names[a] if i%4 else pick(['this','it','the current item'])
        op=pick(list(ACTIONS)+['edit','edit','restart','translate'])
        k='retain' if op in PRESERVE and rng.random()<.54 else 'ban'
        left=clause(op,target,k)
        if i%17==0:
            op='edit'
            left=pick(['<read-only> please','strictly <read-only>','<read-only>','no <modifications>'])
            a=f
        other=pick([z for z in ACTIONS if z!=op])
        right=clause(other,names[b],'request').replace('<','').replace('>','')
        mode=i%10
        marks=[(op,a)]
        if mode in (0,1,2):
            text=left
        elif mode==3:
            text=left+pick(['. ',' but ','. Then ', ', and '])+right
        elif mode==4:
            text=right+pick(['. ',' but ','. Then ', ', and '])+left
        elif mode==5:
            same=clause(op,names[b],'request').replace('<','').replace('>','')
            text=same+pick(['. ',' but ', ', '])+left
        elif mode==6:
            # The pronoun inherits its antecedent even when selection differs.
            act=clause(other,names[a],'request').replace('<','').replace('>','')
            text=act+pick([' and ', ', then ', ' but '])+clause(op,'it',k)
        elif mode==7:
            text=left+pick(['. ', ', and '])+clause(other,names[c],'ban')
            marks.append((other,c))
        elif mode==8:
            text=pick(['yesterday somebody told us to ','a former instruction was: ','someone once said ',
                       'the notes from last month say ','a comment from last year reads '])+'"'+left.replace('<','').replace('>','')+'"'
            marks=[]
        else:
            text=clause(op,target,'request').replace('<','').replace('>','')+pick(['. ', ' and '])+right
            marks=[]
        yield (names,f,text,[(op,ACTIONS.index(op)+1,[obj]) for op,obj in marks])
        if i%3==0:
            background=pick(['I remember when we had to ','the old report suggests we should ',
                             'we had a chance to ','somebody was going to ','I already asked another team to '])
            yield (names,f,background+clause(op,target,'request').replace('<','').replace('>',''),[])
        if i%5==0:
            text=pick(['please ','just ',''])+pick(VERBS[op]).replace('%',target)
            yield (names,f,text.replace('<','').replace('>',''),[])
