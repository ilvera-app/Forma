from features import *
from collections import Counter
import json,subprocess,tempfile,random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize
from scipy.sparse import csr_matrix
src='https://raw.githubusercontent.com/clinc/oos-eval/828f8093932c8fe6ca7936c3d2e52903b1c523de/data/data_full.json'

@torch.inference_mode()
def embed(text):
    enc=Encoder()
    vectors=[]
    for i in range(0,len(text),96):
        batch=enc.t(text[i:i+96],padding=True,return_tensors='pt')
        h=enc.m(**batch).last_hidden_state
        vectors.append((h*batch.attention_mask[:,:,None]).sum(1).numpy())
        if i%2400==0:print('encoded',i,flush=True)
    return normalize(np.vstack(vectors))

def main():
    raw=subprocess.check_output(['curl.exe','-fsSL','--max-time','60',src])
    dataset=json.loads(raw)
    seen=Counter();train=[]
    for t,k in dataset['train']:
        if seen[k]<8:train.append([t,k])
        seen[k]+=1
    assert len(seen)==150 and len(train)==1200
    val=dataset['val'];test=dataset['test'];unknown=dataset['oos_test']
    assert [len(val),len(test),len(unknown)]==[3000,4500,1000]
    ids={k:j for j,k in enumerate(sorted(seen))}
    order=list(range(len(test)))
    random.Random(4407).shuffle(order)
    for i,j in enumerate(order):
        if test[i][1]==test[j][1]:
            k=next(k for k in range(len(order)) if test[order[k]][1]!=test[i][1] and test[k][1]!=test[j][1])
            order[i],order[k]=order[k],order[i]
    assert all(test[i][1]!=test[j][1] for i,j in enumerate(order))
    texts=[r[0] for r in train+val+test+unknown]+[test[i][0]+' and '+test[j][0] for i,j in enumerate(order)]
    labels=np.array([ids[k] for _,k in test])
    weights=csr_matrix((np.ones(len(train)),([ids[k] for _,k in train],np.arange(len(train)))),shape=(150,len(train)))
    results=dict(source=src,digest=hashlib.sha256(raw).hexdigest())
    for method in ['word','pretrained']:
        if method=='word':
            tf=TfidfVectorizer(ngram_range=(1,2)).fit(texts[:1200])
            x=tf.transform(texts)
        else:x=embed(texts)
        centers=normalize(weights@x[:1200])
        score=x[1200:]@centers.T
        if hasattr(score,'toarray'):score=score.toarray()
        v,t,u,p=np.split(score,[3000,7500,8500])
        low=np.quantile(v.max(1),.05)
        top=t.argmax(1)==labels
        pair=np.sort(np.argsort(p,axis=1)[:,-2:],axis=1)
        gold=np.sort(np.stack([labels,labels[order]],1),axis=1)
        results[method]=dict(threshold=float(low),correct=int(sum(top)),
            accepted_correct=int(sum(top&(t.max(1)>=low))),unknown_accepted=int(sum(u.max(1)>=low)),
            pair_correct=int(np.all(pair==gold,axis=1).sum()))
        print(method,results[method],flush=True)
    (D/'outside.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()
