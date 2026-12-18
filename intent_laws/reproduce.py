"""Run the relational preview against an unmodified historical checkout. No test patch here."""
from .induction import OUT,CACHE,DEV,LOCAL
from . import relations as engine
from studies.horizon_index import open_tree,open_db
from forma.paths import *
import zlib,contextlib


def run():
    rows=read(LOCAL/"requests.json")
    r=next(t for t in rows if t["id"]==DEV)
    paths=dict(open_tree(r["repo"])[DEV])
    with contextlib.closing(open_db(r["repo"]))as con:
        def load(path):
            if path not in paths:return
            f=con.execute("select code from sources where hash=?",(paths[path],)).fetchone()
            return zlib.decompress(f[0]).decode()if f else None
        trial=engine.investigate(r["brief"],load)
        print(trial.get("status"),trial.get("before"),trial.get("stages"),trial.get("patch"),flush=True)
        if "code"not in trial:return
        report=dict(id=DEV,commit=r["commit"],engine=sha(engine.__file__),runner=sha(__file__),proposal=trial,
            eligible=[q["id"]for q in rows if engine.extract(q["brief"])])
        seal(OUT/"development.json",report)
        atomic(OUT/"development.patch",trial["patch"].encode())


if __name__=="__main__":run()
