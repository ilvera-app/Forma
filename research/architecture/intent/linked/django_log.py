"""A new disposable Django admin log, isolated from the earlier Django-reversion study."""
from pathlib import Path
import sys,sqlite3,random,hashlib
from datetime import datetime,timezone
from binding import bind,signatures
D=Path(__file__).resolve().parent
SITE=D.parents[1]/'perception/transfer/env/Lib/site-packages'
sys.path.insert(0,str(SITE))
import django
from django.conf import settings

CARD=dict(file='component-59',body='enable caching',reference='Asset list',person='cedric',instant='1691210099')
A=dict(file='component-11',body='add footer',reference='Team view',person='dana',instant='1682905528')
B=dict(file='component-23',body='remove shadow',reference='Input page',person='max',instant='1699219182')


def start(database):
    settings.configure(INSTALLED_APPS=['django.contrib.contenttypes','django.contrib.auth','django.contrib.admin'],
        DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':str(database)}},
        USE_TZ=True,TIME_ZONE='UTC',SECRET_KEY='throwaway-research-project')
    django.setup()
    from django.core.management import call_command
    call_command('migrate',interactive=False,verbosity=0)
    from django.contrib.auth.models import User
    from django.contrib.admin.models import LogEntry,CHANGE
    from django.contrib.contenttypes.models import ContentType
    actor={c['person']:User.objects.create(username=c['person']) for c in (A,B,CARD)}
    kind=ContentType.objects.create(app_label='demonstration',model='component')
    def write(c):
        return LogEntry.objects.create(user=actor[c['person']],object_id=c['file'],object_repr=c['reference'],
            action_time=datetime.fromtimestamp(int(c['instant']),timezone.utc),change_message=c['body'],
            action_flag=CHANGE,content_type=kind).pk
    return write


def observe(database):
    write=start(database)
    rng=random.Random(92113)
    keys=sorted(CARD)
    rng.shuffle(keys)
    calibration=[{k:(A if b else B)[k] for k,b in zip(keys,row,strict=True)} for row in signatures(len(keys),92113)]
    trials=[CARD]+[dict(CARD,**{k:B[k]}) for k in ('person','instant','file','body','reference')]
    trials.extend([CARD,dict(CARD,person=B['person'],instant=B['instant'])])
    values=calibration+trials
    indexes=list(range(len(values)))
    rng.shuffle(indexes)
    ids={i:str(write(values[i])) for i in indexes}
    from django.db import connections
    connections.close_all()
    raw=sqlite3.connect(database.as_uri()+'?mode=ro',uri=True)
    try:
        # Keep surrogate keys and unrelated columns as potential confounders.
        cur=raw.execute("""SELECT a.id,a.object_id,u.username,a.action_flag,
                           a.object_repr,a.change_message,strftime('%s',a.action_time),a.content_type_id
                           FROM django_admin_log a JOIN auth_user u ON a.user_id=u.id""")
        names=[hashlib.sha256(('audit-'+str(j)).encode()).hexdigest()[:14] for j in range(len(cur.description))]
        rows={str(row[0]):dict(zip(names,row,strict=True)) for row in cur.fetchall()}
    finally:raw.close()
    samples=[(c,rows[ids[i]]) for i,c in enumerate(calibration)]
    m=bind(samples)
    if len(m)!=len(CARD):raise ValueError("unidentifiable mapping")
    keys=[ids[i+len(samples)] for i in range(len(trials))]
    groups=[[0],[1],[2],[3],[4],[5],[0,6],[7],[1,2],[0,1],[0,2],[0,7],[1,7],[2,7],[0,1,2,7]]
    return samples,m,[{keys[j]:rows[keys[j]] for j in g} for g in groups]


def independent():
    from django.db import connections
    from django.contrib.admin.models import LogEntry
    try:
        return {str(entry.pk):dict(file=entry.object_id,body=entry.change_message,reference=entry.object_repr,
                      person=entry.user.username,instant=str(int(entry.action_time.timestamp())))
                for entry in LogEntry.objects.select_related('user').all()}
    finally:connections.close_all()

if __name__=='__main__':
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        samples,m,windows=observe(Path(d)/'app.sqlite3')
        db=independent()
        for w in windows:
            for i,b in w.items():assert {k:b[c] for k,c in m.items()}==db[i]
        print(django.get_version(),len(db),len(windows))
