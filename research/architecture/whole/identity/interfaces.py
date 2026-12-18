"""Execute installed software only, on synthetic data in disposable local directories."""
from __future__ import annotations
from pathlib import Path
from io import StringIO
import os,sys,shutil,subprocess,tempfile,random,time,platform,hashlib,itertools
import setuptools
from setuptools.dist import Distribution
from importlib import metadata
from contextlib import contextmanager
from design import D,N,RAW,read,sha,save

AUTHOR=[
    ('Alice Walker','Coral Winter'),('aw@example.invalid','cw@example.invalid'),('1609495200 +0000','1609498800 +0000'),
    ('Denny Martin','Ester Murphy'),('dm@example.invalid','em@example.invalid'),('1609502400 +0000','1609506000 +0000'),
    ('Write color','Write label'),('First entry','Later entry'),('moda.txt','modb.txt'),('alpha\n','omega\n')]
PACKAGE=[
    ('sample-alpha','sample-omega'),('1.0.0','2.0.0'),('Mandy Adler','Oswin Brown'),
    ('ma@example.invalid','ob@example.invalid'),('Nolan Young','Talia Henry'),
    ('ny@example.invalid','th@example.invalid'),('https://alpha.invalid','https://omega.invalid'),
    ('BSD-2-Clause','BSD-3-Clause'),('First entry','Later entry'),('unit,blue','unit,gold')]
ATTRS=('name','version','maintainer','maintainer_email','author','author_email','url','license','description','keywords')
SOURCES=('git','package')

def git_info():
    path=Path(shutil.which('git')).resolve(strict=True)
    return dict(tool='git',version=subprocess.check_output([str(path),'version']).decode().strip(),binary=sha(path))
def pkg_info():
    return dict(tool='package',python=platform.python_version(),writer=setuptools.__version__,reader=sha(metadata.__file__))
def pick(choices,state):
    return [t[(state>>i)&1]for i,t in enumerate(choices)]
def lines(b):
    return [line.decode('ascii')for line in b.splitlines()]

class Git:
    def __init__(self,tmp):
        self.home=tmp
        self.repo=tmp/'repo';self.repo.mkdir()
        self.path=shutil.which('git')
        self.env={k:v for k,v in os.environ.items()if k.upper()in ('SYSTEMROOT','WINDIR','TEMP','TMP','PATH','PATHEXT','COMSPEC')}
        self.env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,GIT_ATTR_NOSYSTEM='1',
                        HOME=str(tmp),USERPROFILE=str(tmp),XDG_CONFIG_HOME=str(tmp),GIT_TERMINAL_PROMPT='0',LC_ALL='C',LANG='C',TZ='UTC')
        empty=tmp/'empty';empty.mkdir()
        self.run('init','--initial-branch=main','--quiet','--template='+str(empty),'.')
        self.base=self.commit(0,self.object('mktree'),[])
        self.trees={}
        for x,y in itertools.product(range(2),repeat=2):
            blob=self.object('hash-object','-w','--stdin',data=AUTHOR[9][y].encode())
            self.trees[x,y]=self.object('mktree',data=f'100644 blob {blob}\t{AUTHOR[8][x]}\n'.encode())
    def run(self,*args,data=b'',**overrides):
        p=subprocess.run([self.path,'-c','core.autocrlf=false','-c','core.hooksPath='+str(self.home/'empty'),
                          *args],cwd=self.repo,env=dict(self.env,**overrides),input=data,capture_output=True,timeout=20)
        if p.returncode:raise RuntimeError([args,p.stderr.decode(errors='replace')])
        return p.stdout
    def object(self,*args,**kw):
        return self.run(*args,**kw).strip().decode('ascii')
    def commit(self,state,tree,parents):
        a,b,c,d,e,f,g,h,*_=pick(AUTHOR,state)
        return self.object('commit-tree',tree,*parents,data=f'{g}\n\n{h}\n'.encode(),
                           GIT_AUTHOR_NAME=a,GIT_AUTHOR_EMAIL=b,GIT_AUTHOR_DATE=c,
                           GIT_COMMITTER_NAME=d,GIT_COMMITTER_EMAIL=e,GIT_COMMITTER_DATE=f)
    def __call__(self,state):
        tree=self.trees[(state>>8)&1,(state>>9)&1]
        child=self.commit(state,tree,['-p',self.base])
        patch=self.run('format-patch','-1','--no-signature','--full-index','--stdout',child)
        facts=self.run('mailinfo','message','patch',data=patch)
        more=[(self.repo/f).read_bytes()for f in ('message','patch')]
        return [lines(patch),lines(facts)+lines(more[0])+lines(more[1])]

class Package:
    def __init__(self,tmp):
        self.dest=tmp/'sample.dist-info'
        self.dest.mkdir()
    def __call__(self,state):
        values=dict(zip(ATTRS,pick(PACKAGE,state),strict=True))
        # Skip discovery of user configuration or optional local project settings.
        dist=Distribution(values)
        buf=StringIO()
        dist.metadata.write_pkg_file(buf)
        b=buf.getvalue().encode('ascii')
        (self.dest/'METADATA').write_bytes(b)
        headers=metadata.Distribution.at(self.dest).metadata
        return [lines(b),[str(k)+' '+str(v)for k,v in headers.items()]]

def anonymize(raw,source):
    widths=list(map(len,raw[0]))
    assert all(list(map(len,a))==widths for a in raw.values())
    results={}
    for parts in (1,2):
        def vector(row):return list(itertools.chain(*row[:parts]))
        baseline=vector(raw[0])
        perm=list(range(len(baseline)))
        random.Random('25217-'+source+str(parts)).shuffle(perm)
        results['one' if parts==1 else 'both']={str(x):[int((v[i]!=baseline[i]))for i in perm]for x,a in raw.items()for v in [vector(a)]}
    return results

def collect(source,stage):
    spec=read(D/'design.json')
    assert all(sha(D/f)==h for f,h in spec['sources'].items())
    assert sha(D/'interfaces.py')==read(D/'lock.json')['modules']['interfaces.py']
    assert read(D/'lock.json')['design']==sha(D/'design.json')
    probes=[0,*spec['query']['separated']]
    corpus=RAW/(source+'-'+stage+'.json')
    if corpus.exists():
        print('exists',corpus);return
    start=time.perf_counter()
    if stage=='study':settings=probes
    elif stage=='held':
        from observer import verify
        verify()
        settings=[0,*sorted(set(range(1,1<<N))-set(probes)),*probes[1:]]
    else:raise ValueError(stage)
    raw={}
    with tempfile.TemporaryDirectory(prefix='f-observe-')as tmp:
        backend={'git':Git,'package':Package}[source](Path(tmp))
        for i,x in enumerate(settings):
            raw[x]=backend(x)
            if (i+1)%128==0:print(source,i+1,round(time.perf_counter()-start,3),flush=True)
    info={'git':git_info,'package':pkg_info}[source]()
    assert info==read(D/'lock.json')['environment'][source]
    elapsed=time.perf_counter()-start
    public=anonymize(raw,source)
    if stage=='held':
        assert all(raw[x]==v for k,v in read(RAW/(source+'-study-native.json')).items()for x in [int(k)])
    native=RAW/(source+'-'+stage+'-native.json')
    save(native,raw)
    save(corpus,public)
    save(RAW/(source+'-'+stage+'-cost.json'),dict(version=info,seconds=round(elapsed,4),steps=len(settings),original=sha(native),public=sha(corpus)))
    print('collected',source,stage,len(settings),round(elapsed,3),flush=True)

if __name__=='__main__':
    assert __debug__
    for source in sys.argv[2:]or SOURCES:collect(source,sys.argv[1])
