"""Reusable bounded CPU workers for anonymous two-example requests. No project execution."""
from concurrent.futures import ProcessPoolExecutor
from .paths import HOME,STATE,require

def _initialize():
    global _bank,_limit
    from threadpoolctl import threadpool_limits
    from . import focus_review
    _bank=focus_review.load(STATE/"focus",HOME/"results/focus")
    _limit=threadpool_limits(limits=1)

def _predict(examples):
    from . import focus_review
    from .imagine import Situation
    from .paths import key
    require(len(examples)==2 and len(examples[0][0])<=4,"Expected two observations and at most four arguments")
    Situation(examples)
    require(key(examples[0][0])!=key(examples[1][0]),"Repeated call")
    return focus_review.predict(examples,_bank)

class Pool:
    """Use as a context manager under a guarded main on Windows. Results are unverified."""
    def __init__(self,workers=4):
        require(type(workers)is int and 1<=workers<=4,"Expected one to four workers")
        self.workers=workers
        self._pool=None

    def __enter__(self):
        require(self._pool is None,"Already active")
        self._pool=ProcessPoolExecutor(self.workers,initializer=_initialize)
        return self

    def predict(self,batch):
        require(self._pool is not None,"Use within a context manager")
        require(0<len(batch)<=2048,"Expected a batch of 1 to 2048 requests")
        return list(self._pool.map(_predict,batch,chunksize=2))

    def __exit__(self,kind,value,traceback):
        self._pool.shutdown(wait=True,cancel_futures=True)
        self._pool=None
