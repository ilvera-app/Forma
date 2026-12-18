"""Native uncompressed USTAR. Observe via tarfile, grade from bytes using fixed header offsets."""
from pathlib import Path
import tempfile,hashlib,tarfile,io,json,random
import verified2
FIELDS=['file','body','reference','person','instant']

def write(path):
    base=dict(file='manual/tables.txt',body='sample table 28',reference='team18',person='rhea',instant=1620900000)
    other=dict(file='src/plot.txt',body='data set 10',reference='team21',person='owen',instant=1640900000)
    first=dict(file='logs/output.txt',body='archive start',reference='team45',person='nina',instant=1642000000)
    calibration=[first]+[dict(first,**{f:other[f]}) for f in FIELDS]
    entries=calibration+[base]+[dict(base,**{f:other[f]}) for f in FIELDS]+[base]
    with tarfile.open(path,'w',format=tarfile.USTAR_FORMAT) as tar:
        for i,row in enumerate(entries):
            ent=tarfile.TarInfo(row['file'])
            ent.uname=row['person']
            ent.gname=row['reference']
            ent.mtime=row['instant']
            ent.uid=200+7*i
            ent.gid=580
            raw=row['body'].encode()
            ent.size=len(raw)
            tar.addfile(ent,io.BytesIO(raw))
    return calibration,base

def view(path):
    def opaque(s):return hashlib.sha256(('tar2/'+s).encode()).hexdigest()[:20]
    with tarfile.open(path,'r:') as tar:
        rows={}
        for i,t in enumerate(tar):
            data=dict(t.get_info(),bytes=tar.extractfile(t).read().decode())
            rows[str(i)]={opaque(k):v for k,v in data.items() if type(v) in (str,int)}
    return rows

def native(path):
    raw=path.read_bytes()
    i=0
    data={}
    while any(raw[i:i+512]):
        block=raw[i:i+512]
        assert block[257:262]==b'ustar'
        def string(a,b):return block[a:b].split(b'\0')[0].decode()
        size=int(string(124,136),8)
        row=dict(file=string(0,100),person=string(265,297),reference=string(297,329),
                 instant=int(string(136,148),8),body=raw[i+512:i+512+size].decode())
        data[str(len(data))]=row
        i+=512+((size+511)//512)*512
    assert len(data)==13
    return data

def windows(rows):
    return [{str(i):rows[str(i)] for i in seq} for seq in [[6],[10],[11],[8],[9],[7],[6,12]]]

def exercise(path,guesses,requirements,save):
    calibration,card=write(path)
    rows=view(path)
    pairs=[(c,rows[str(i)]) for i,c in enumerate(calibration)]
    binding=verified2.bind(pairs)
    assert set(binding)==set(FIELDS)
    windows2=windows(rows)
    out=[verified2.assess(g,binding,card,windows2,requirements) for g in guesses]
    save.write_text(json.dumps(out))
    checks=0
    for goal,roles in requirements.items():
        assert verified2.match(roles,binding,card,windows2[0])=='6'
        assert verified2.match(roles,binding,card,windows2[-1]) is None
        for role in roles:
            col=binding[role]
            absent={k:v for k,v in rows['6'].items() if k!=col}
            tied=verified2.bind([(a,dict(b,twin=a[role])) for a,b in pairs])
            assert role not in tied
            for window,link in [({'x':absent},binding),({'x':absent,'y':rows['6']},binding),
                                (windows2[0],tied),(windows2[0],{})]:
                assert verified2.match(roles,link,card,window) is None
                checks+=1
    return card,checks

def grade(path,card,labels,guesses,save):
    records=windows(native(path))
    scores=dict(exact=0,ambiguous=0,correct=0,false=0,possible=0)
    for y,g,links in zip(labels,guesses,json.loads(save.read_text()),strict=True):
        if g==y:scores['ambiguous' if y=='clarify' else 'exact']+=1
        for candidates,hit in zip(records,links,strict=True):
            matches=[i for i,row in candidates.items() if y!='clarify' and row['file']==card['file']
                and row['body']==card['body'] and row['reference']==card['reference']
                and (y=='shared' or row['person']==card['person']) and (y!='timed' or row['instant']==card['instant'])]
            if len(matches)==1:scores['possible']+=1
            if hit is not None:scores['correct' if [hit]==matches else 'false']+=1
    assert scores['possible']==120
    return scores
