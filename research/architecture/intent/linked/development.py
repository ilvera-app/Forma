"""Score earlier exposed wording. Never use these rows to fit a network."""
from forecast import *
import json, random
from collections import Counter

PATHS = ('goals/questions','repair/questions','repair/archive2','assurance/mail','assurance/tags','assurance/followup')


def cases():
    return [[line.split('|',1) for line in (I/(f+'.txt')).read_text(encoding='utf8').splitlines()] for f in PATHS]


def score(rows, predicted):
    c = Counter(exact=0,ambiguous=0,correct=0,possible=0,false=0)
    errors = []
    for (label,text),pred in zip(rows,predicted,strict=True):
        true = int(LINKS[LABELS.index(label)])
        c['ambiguous' if true==0 else 'exact'] += int(pred==true)
        # Only the first three singleton contrasts are in the original seven windows.
        c['correct'] += (true & pred & 7).bit_count()
        c['possible'] += (true & 7).bit_count()
        c['false'] += (pred & ~true & 7).bit_count()
        if pred != true:
            errors.append((label,disclose(pred),text))
    assert c['possible']==120
    return dict(counts=dict(c),errors=errors)


def vectors_for(rows):
    indices = list(range(len(rows)))
    random.Random(1276).shuffle(indices)
    corpus = [words(rows[j][1]) for j in indices]
    trained = {tuple(words(t)) for k,t in json.loads((D/'training.json').read_text())}
    assert all(tuple(t) not in trained for t in corpus)
    encoder = Encoder()
    return [encoder.embed([t])[0] for t in corpus], indices


def run():
    data = cases()
    flat = [row for group in data for row in group]
    vectors,indices = vectors_for(flat)
    results = {}
    for key,probs in predict(load(D/'forecasts.pt'),vectors).items():
        predictions = [None]*len(flat)
        for i,p in zip(indices,probs,strict=True):
            predictions[i] = decide(p)
        results[key] = [score(g,predictions[80*j:80*j+80]) for j,g in enumerate(data)]
        print(key,[tuple(a["counts"][k] for k in ("exact","ambiguous","correct","false")) for a in results[key]])
    (D/'development.json').write_text(json.dumps(results,indent=2))


if __name__ == '__main__':
    run()
