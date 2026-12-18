"""Independent observation of signed-action training, literary scope training and exposed requests."""
from counterclaim import *
from reading import public,material
CBASE='https://raw.githubusercontent.com/mosharafhossain/negation-cue/03cb052efdb205efdf403223a71764237a353f6e/data/cd-sco/corpus/training_dev/training_dev.txt'
CDIGEST='ea966b062893cdc18d8d74b1c635f50db623f3f6e9d605fa4e3e262272901e64'
RELATION='The speaker wants the action to be performed.'
def scopes():
    p=CACHE/'scopes.conll'
    if not p.exists():
        r=get(CBASE,5000000)
        assert hashbytes(r)==CDIGEST
        with p.open('xb') as f:f.write(r)
    assert sha(p)==CDIGEST
    all_examples=[]
    for part in p.read_text(encoding='utf8').strip().split('\n\n'):
        sentences=[v.split('\t')for v in part.splitlines()if v]
        t=[];m=[]
        if not sentences:continue
        for row in sentences:
            start=len(t)
            items=words(row[3])
            t.extend(items)
            m.extend([row]*len(items))
        if not (1<=len(t)<=100):continue
        scopes=[]
        if len(sentences[0])>8:
            for j in range(7,len(sentences[0]),3):
                cue=[i for i,row in enumerate(m) if row[j]!='_']
                area=[i for i,row in enumerate(m) if row[j+1]!='_']
                if cue:scopes.append((cue,area))
        all_examples.append((t,scopes))
    return all_examples
def sets(tag):
    if tag=='teaching':return [r[0]for r in material('acts')[0]]
    if tag=='auxiliary':return [r[0]for r in scopes()]
    if tag=='public':return [r[0] for r in public('acts')]
    raise ValueError(tag)
def read_words(token,tokens):
    sentence=' '.join(tokens)
    index=[]
    for i,w in enumerate(tokens):index.extend([i]*(len(w)+1))
    enc=token.encode(sentence,RELATION)
    # SentencePiece prefixes the next token with a space. Map its final nonblank character.
    ids=[index[b-1] if b>a and t==0 and sentence[a:b].strip() else -1 for (a,b),t in zip(enc.offsets,enc.type_ids)]
    # For characters tokenized separately, exact offsets must survive. Ignore only empty separators.
    if set(range(len(tokens)))-set(ids):
        raise ValueError(('word alignment',len(tokens),set(range(len(tokens)))-set(ids)))
    if len(enc.ids)>256:raise ValueError('overlength')
    return enc,ids
@torch.inference_mode()
def encode_tokens(net,seq):
    full=[read_words(net.t,w)for w in seq]
    width=max(len(e.ids)for e,_ in full)
    x=torch.tensor([e.ids+[0]*(width-len(e.ids)) for e,_ in full])
    valid=torch.arange(width)<torch.tensor([len(e.ids) for e,_ in full])[:,None]
    output=net.net(input_ids=x,attention_mask=valid.long(),output_hidden_states=True)
    layers=output.hidden_states
    features=layers[6]+layers[10]+.5*layers[12]
    result=[]
    for j,(e,pos) in enumerate(full):
        z=torch.zeros(len(seq[j])+1,384)
        z.index_add_(0,torch.tensor(pos)+1,features[j,:len(pos)])
        result.append(F.normalize(z[1:],dim=1).half())
    return nn.utils.rnn.pad_sequence(result,batch_first=True)
def generate(net,tag):
    seq=sets(tag)
    unique=list(dict.fromkeys(map(tuple,seq)))
    code=batchkey([unique,RELATION,sha(Path(__file__)),sha(NLI/'model.safetensors')])
    order=sorted(range(len(unique)),key=lambda i:len(unique[i]))
    begin=time.time()
    folder=CACHE/('scoping-'+tag)
    folder.mkdir(exist_ok=True,parents=True)
    verified_files={}
    for b in range(0,len(order),384):
        ix=order[b:b+384]
        p=folder/f'{code[:12]}-{b}.safetensors'
        if not p.exists():
            values=[]
            for j in range(0,len(ix),24):
                values+=list(encode_tokens(net,[unique[i]for i in ix[j:j+24]]))
            h=nn.utils.rnn.pad_sequence(values,batch_first=True)
            data={'index':torch.tensor(ix),'x':h}
            save_file(data,str(p.with_suffix('.partial')))
            p.with_suffix('.partial').rename(p)
        verified_files[p.name]=sha(p)
        print(tag,b+len(ix),len(order),round(time.time()-begin,1),flush=True)
    put(ROOT/f'scopes-{tag}.json',dict(code=code,unique=len(unique),source=batchkey(seq),files=verified_files))
if __name__=='__main__':
    assert __debug__
    survey=Survey()
    for name in sys.argv[1:]:
        if name=='check':
            for key in ('teaching','public','auxiliary'):
                all_items=sets(key)
                print(key,len(all_items),max(len(read_words(survey.t,w)[0].ids)for w in all_items),flush=True)
        else:generate(survey,name)
