"""Interpretation proposes a requirement set. A separate matcher checks the evidence."""
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC

requirements={'personal':('file','body','reference','person'),
              'shared':('file','body','reference'),
              'timed':('file','body','reference','person','instant')}
question='Should I check this exact submission from anyone, from you, or from you at the specified time?'

def fit():
    labels,text=zip(*(s.split('|',1) for s in Path(__file__).with_name('training.txt').read_text().splitlines()))
    views=[]
    for analyzer,ngram in [('word',(1,2)),('char_wb',(3,5))]:
        vec=TfidfVectorizer(analyzer=analyzer,ngram_range=ngram,sublinear_tf=True)
        clf=LinearSVC(C=2,random_state=13).fit(vec.fit_transform(text),labels)
        views.append((vec,clf))
    return views

def interpret(views,text):
    votes=[]
    for vec,clf in views:
        scores=clf.decision_function(vec.transform([text]))[0]
        order=scores.argsort()
        votes.append((str(clf.classes_[order[-1]]),float(scores[order[-1]]-scores[order[-2]])))
    word=votes[0][0]
    choice=word if all(k==word and margin>=0.15 for k,margin in votes) else 'clarify'
    return dict(goal=choice,word=word,votes=votes,required=list(requirements.get(choice,())),
                ask=question if choice=='clarify' else None,permission=None)

def bind(examples):
    roles=set.intersection(*(set(card) for card,_ in examples))
    columns=set.intersection(*(set(record) for _,record in examples))
    binding={}
    for role in roles:
        target=[card[role] for card,_ in examples]
        matches=[k for k in columns if [row[k] for _,row in examples]==target]
        if len(set(target))>1 and len(matches)==1:binding[role]=matches[0]
    return binding

def decide(goal,binding,card,observations):
    fields=requirements.get(goal)
    if not fields:return None
    if not all(k in binding and card.get(k) is not None for k in fields):return None
    hits=[ident for ident,row in observations.items() if all(row.get(binding[k])==card[k] for k in fields)]
    return hits[0] if len(hits)==1 else None
