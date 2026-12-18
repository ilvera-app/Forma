"""Diagnostic only. Can an observed result identify an account-scoped lookup?"""
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("create table receipt(account text, request text, draft text, revision integer)")
queries = {
    "scoped": "select revision from receipt where request=:r and draft=:d and account=:a",
    "unscoped": "select revision from receipt where request=:r and draft=:d",
    "wrong binding": "select revision from receipt where request=:r and draft=:d and account=:other",
}
for accounts, expected in [("A", [[7],[7],[]]), ("B", [[],[7],[7]]), ("AB", [[7],[7,7],[7]])]:
    db.execute("delete from receipt")
    db.executemany("insert into receipt values (?, 'R','D',7)", [(a,) for a in accounts])
    results = []
    for name, sql in queries.items():
        rows = [row[0] for row in db.execute(sql, dict(r="R",d="D",a="A",other="B"))]
        print(accounts, name, rows)
        results.append(rows)
    if results != expected:
        raise AssertionError((accounts,results))
db.close()
