"""Independent repositories for specification-only transfer."""
from . import field_sources as fs
from .field_owner import snapshot
from .field_sources import *
EXTRA=['rspeer/python-ftfy', 'Suor/funcy', 'python-grapheme/grapheme', 'thombashi/DateTimeRange', 'python-validators/validators', 'py-moneyed/py-moneyed', 'Pylons/webob', 'SethMMorton/natsort', 'regebro/roman', 'PyCQA/pycodestyle', 'albertosottile/python-string-utils', 'tkrajina/gpxpy']
def get(repo):
    if repo not in fs.REPOS:fs.REPOS.append(repo)
    acquire(repo)
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(get,EXTRA))
