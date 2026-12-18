import sys; sys.path.insert(0,(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg2/lib'))
from srv import Srv
s=Srv()
def ev(cand,names,rows): 
    r=s.call('eval',names=names,cand=cand,rows=rows); return [o and o['v'] for o in r['outs']]
# count 'a' chars via foldc
c=['foldc',['var','p0'],['lit',0],'acc','ch',['if',['eq',['var','ch'],['lit','a']],['add',['var','acc'],['lit',1]],['var','acc']]]
print(ev(c,['p0'],[['banana'],['xyz'],['']]))
# sum range
c=['foldn',['var','p0'],['lit',0],'acc','i',['add',['var','acc'],['var','i']]]
print(ev(c,['p0'],[[5],[0],[-3],[{'$num':'Infinity'}]]))
# findi
c=['findic',['var','p0'],'q',['eq',['var','q'],['lit','n']]]
print(ev(c,['p0'],[['banana'],['xyz']]))
# recursion: fact
c=['if',['le',['var','p0'],['lit',1]],['lit',1],['mul',['var','p0'],['self',['sub',['var','p0'],['lit',1]]]]]
print(ev(c,['p0'],[[5],[1],[100],[-4]]))
# set size distinct chars
c=['ssize',['foldc',['var','p0'],['snew'],'a','c',['sadd',['var','a'],['var','c']]]]
print(ev(c,['p0'],[['banana'],['']]))
c=['tonum',['var','p0']]; print(ev(c,['p0'],[[' 12 '],['0x1f'],['abc'],['']]))
s.close()
