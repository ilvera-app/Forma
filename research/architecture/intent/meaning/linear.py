"""Learn state deltas with an order-limited text baseline."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from pathlib import Path
import numpy as np
from interface import tokens
def rows(samples):
    for names,focus,turn,before,after in samples:
        for i in range(len(names)):
            text=tokens(names,focus,turn,i)+[f'prev{k}v{v}' for k,v in enumerate(before[i])]
            yield ' '.join(text),before[i],after[i]
def fit(samples):
    text,p,y=zip(*rows(samples))
    vec=TfidfVectorizer(ngram_range=(1,2),token_pattern=r'(?u)\b\w+\b')
    x=vec.fit_transform(text)
    label=np.where(np.array(p)==np.array(y),-1,y)
    classifiers=[LinearSVC(C=2,random_state=4041).fit(x,c) for c in label.T]
    def infer(examples):
        t,p,_=zip(*rows(examples))
        x=vec.transform(t)
        scores=np.stack([m.predict(x) for m in classifiers],1)
        return np.where(scores==-1,p,scores).reshape(len(examples),-1,5)
    return infer
