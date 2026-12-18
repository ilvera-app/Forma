"""Batch reconciliation of invoice lines."""
import sqlite3

rules = {
    'gross': 'select amount from lines',
    'opening': 'select amount from lines group by account having min(id)',
    'closing': 'select amount from lines group by account having max(id)',
    'ceiling': 'select max(amount) amount from lines group by account',
    'floor': 'select min(amount) amount from lines group by account',
    'distinct': 'select distinct account,amount from lines',
    'transition': '''select amount from (select *,lag(account) over(order by id) prior from lines)
                     where prior is not account''',
    'double': '''select amount from (select *,row_number() over(partition by account order by id) pos
                 from lines) where pos<=2'''
}

def execute(sql, batches):
    db = sqlite3.connect(':memory:')
    try:
        db.execute('create table lines(id integer primary key,account,amount,region)')
        answers = []
        for batch in batches:
            db.execute('delete from lines')
            db.executemany('insert into lines(account,amount,region) values(?,?,?)',batch)
            answers.append(db.execute('select sum(amount) from ('+sql+')').fetchone()[0])
        return answers
    finally:
        db.close()
