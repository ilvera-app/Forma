from pathlib import Path
import json,sys,hashlib,time,sqlite3,tempfile,os
D=Path(__file__).resolve().parent
assert __debug__ and hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest().upper()==(D/'protocol.sha256').read_text().strip()
sys.dont_write_bytecode=True
sys.path[:0]=[str(D.parent),str(D.parents[1]/'perception/project/field/perception')]
import run as app
import observe as obs
from store import digest,encode
from checkpoint import Checkpoints
routes={'I':'/','A':'/1/update','B':'/2/update','F':'/5/update','C':'/create'}
T=app.TEMPLATE
preferred=T+'banner.html'
fallback=T+'alt.html'
edit=T+'blog/update.html'
new=T+'blog/create.html'
def open_app(path):
    app.DBPATH=str(path)
    return sqlite3.connect(path,timeout=2,cached_statements=0)
def initialize(db):
    app.setup(db,'settings')
    app.change(db,["update post set author_id=1 where id=2",
        (app.INDEX,app.base[app.INDEX]+b"\n{% include ['banner.html','alt.html'] %}\n"),
        (fallback,b'News')])
def schedule():
    return [
    ('docs',[('README.rst',b'Read me')]),
    ('edit 1',["update post set body='One changed' where id=1"]),
    ('insert 5',[app.insert]),
    ('edit 2',["update post set body='Two changed' where id=2"]),
    ('orphan',["insert into post values(4,4,'2025-01-04 00:00:00','Hidden','Four')"]),
    ('join',["insert into user values(4,'D','-')"]),
    ('equivalent banner',[(preferred,b'News')]),
    ('old fallback',[(fallback,b'Deprecated')]),
    ('new banner',[(preferred,b'Today')]),
    ('edit form',[(edit,app.base[edit]+b'Edit page')]),
    ('parent',[(app.HELPER,app.base[app.HELPER]+b'Footer')]),
    ('environment',[('@'+app.ENV,b'/local')]),
    ('flag',[('instance/feature.flag',b'')]),
    ('shadowed setting',[('@'+app.ENV,b'/alternate')]),
    ('enable plugin',[('instance/plugins/active',b'')]),
    ('remove plugin',[('instance/plugins/active',None)]),
    ('remove flag',[('instance/feature.flag',None)]),
    ('account',["update user set username='New author' where id=1"]),
    ('delete 5',['delete from post where id=5']),
    ('edit form again',[(edit,app.base[edit]+b'New form')]),
    ('unrelated user',["update user set username='Other' where id=3"]),
    ('empty',['delete from post']),
    ('first row',["insert into post values(1,1,'2025-02-01 00:00:00','New','First')"]),
    ('create template',[(new,app.base[new]+b'Create form')])]
def result(plan):return [plan['status'],digest(plan['body'])]
def start():return time.perf_counter_ns()
def ms(t):return (start()-t)/1e6
def dump(file,data):(D/file).write_text(json.dumps(data,indent=1),encoding='utf8')


def peak():
    # Windows PROCESS_MEMORY_COUNTERS. Query this process only.
    import ctypes as c
    from ctypes import wintypes as w
    class Counters(c.Structure):
        _fields_=[('size',w.DWORD),('faults',w.DWORD),('peak',c.c_size_t),('other',c.c_size_t*7)]
    value=Counters()
    value.size=c.sizeof(value)
    current=c.windll.kernel32.GetCurrentProcess
    current.restype=w.HANDLE
    if not c.windll.psapi.GetProcessMemoryInfo(w.HANDLE(current()),c.byref(value),value.size):
        raise c.WinError()
    return value.peak

