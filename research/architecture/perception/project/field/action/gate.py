"""Apply a sealed proposal inside the transaction that checks its read set."""
import sqlite3,secrets
def setup(db):
    db.executescript("""
    CREATE TABLE version(id integer primary key, v integer not null);
    INSERT INTO version SELECT id,0 FROM post;
    CREATE TABLE epoch(n integer);
    INSERT INTO epoch VALUES(0);
    CREATE TABLE plan(token text primary key, who, target, title, body, epoch);
    CREATE TABLE reads(token text,id integer,v integer,primary key(token,id));
    CREATE TABLE committed(token text primary key, target integer, v integer);
    CREATE TRIGGER inserted AFTER INSERT ON post BEGIN
      INSERT INTO version VALUES(new.id,1) ON CONFLICT(id) DO UPDATE SET v=v+1;
    END;
    CREATE TRIGGER removed AFTER DELETE ON post BEGIN
      UPDATE version SET v=v+1 WHERE id=old.id;
    END;
    CREATE TRIGGER guard BEFORE UPDATE ON post BEGIN
      SELECT CASE WHEN new.id!=old.id OR old.author_id!=new.author_id OR NOT EXISTS(
        SELECT 1 FROM plan p JOIN epoch e ON p.epoch=e.n
        WHERE p.token=active_token() AND p.who=actor() AND p.who=old.author_id
        AND p.target=old.id AND p.title=new.title AND p.body=new.body
        AND EXISTS(SELECT 1 FROM reads WHERE token=p.token AND id=old.id)
        AND NOT EXISTS(SELECT 1 FROM committed WHERE token=p.token)
        AND NOT EXISTS(SELECT 1 FROM reads r LEFT JOIN version v ON r.id=v.id
                        WHERE r.token=p.token AND (r.v!=v.v OR v.id IS NULL))
      ) THEN RAISE(ABORT,'review required') END;
    END;
    CREATE TRIGGER saved AFTER UPDATE ON post BEGIN
      UPDATE version SET v=v+1 WHERE id=new.id;
      INSERT INTO committed SELECT active_token(),new.id,v FROM version WHERE id=new.id;
      SELECT interrupt_here();
    END;
    """)

def observe(db,key,dependencies=()):
    with db:
        db.execute("BEGIN")
        rev=db.execute("select n from epoch").fetchone()[0]
        rows={i:db.execute("select title,body,author_id,v from post join version using(id) where id=?",(i,)).fetchone() for i in set(dependencies)|{key}}
        return rev,rows

def prepare(db,key,title,body,dependencies=(),owner=1,*,basis):
    token=secrets.token_hex(16)
    db.execute('BEGIN IMMEDIATE')
    try:
        seen={}
        for i in set(dependencies)|{key}:
            row=db.execute('select title,body,author_id,v from post join version using(id) where id=?',(i,)).fetchone()
            if row is None or (i==key and row[2]!=owner):raise ValueError('invalid target')
            seen[i]=row
        if (db.execute("select n from epoch").fetchone()[0],seen)!=basis:
            raise ValueError("obsolete basis")
        # Verification and sealing use exactly the same snapshot.
        if not title or not isinstance(body,str):raise ValueError('invalid edit')
        db.execute('insert into plan select ?,?,?,?,?,n from epoch',(token,owner,key,title,body))
        db.executemany('insert into reads values(?,?,?)',[(token,i,row[3]) for i,row in seen.items()])
        db.commit()
        return token,key,title,body
    finally:
        if db.in_transaction:db.rollback()
def bind(db,token,who,stop=lambda:0):
    db.create_function('active_token',0,lambda:token)
    db.create_function('actor',0,lambda:who)
    db.create_function('interrupt_here',0,stop)
def apply(db,plan,who=1,stop=lambda:0):
    token,key,title,body=plan
    bind(db,token,who,stop)
    try:
        with db:
            if db.execute('update post set title=?,body=? where id=?',(title,body,key)).rowcount!=1:return 'review'
        return 'saved'
    except sqlite3.IntegrityError as e:
        if str(e)!='review required':raise
        return 'review'
    except sqlite3.OperationalError as e:
        if e.sqlite_errorcode!=sqlite3.SQLITE_BUSY:raise
        return 'busy'
def receipt(db,token):
    return db.execute('select c.target,c.v,v.v=c.v from committed c join version v on c.target=v.id where token=?',(token,)).fetchone()

def plan_from_reads(db,key,title,derive,owner=1):
    """Record each point read made through the supplied observation function."""
    tracked={}
    with db:
        db.execute('begin')
        epoch=db.execute('select n from epoch').fetchone()[0]
        def get(i):
            row=db.execute('select title,body,author_id,v from post join version using(id) where id=?',(i,)).fetchone()
            if not row or row[2]!=owner:raise ValueError('missing or unrelated input')
            tracked[i]=row
            return row[:2]
        get(key)
        body=derive(get)
    return prepare(db,key,title,body,tuple(tracked),owner,basis=(epoch,tracked))
