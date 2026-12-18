"""Cache immutable observations and candidate features, never verdicts or scores."""
from collections import OrderedDict
from .structural_growth import features
from .consequence_space import describe
from forma.paths import key

class ReplayIndex:
    def __init__(self,max_bytes=32<<20,structural=True):
        self.items=OrderedDict()
        self.limit=max_bytes
        self.size=0
        self.extract=features if structural else describe
    def get(self,source,baseline,options):
        # The feature builder depends on these exact fields and their order.
        signature=key([source,baseline,[(e["lo"],e["hi"],e["text"],e["line"],e["op"],e["weight"])for e in options]])
        if signature in self.items:
            self.items.move_to_end(signature)
            return self.items[signature]
        values=self.extract(source,baseline,options)
        values.setflags(write=False)
        if values.nbytes and values.nbytes<=self.limit:
            while self.size+values.nbytes>self.limit:
                _,gone=self.items.popitem(last=False)
                self.size-=gone.nbytes
            self.items[signature]=values
            self.size+=values.nbytes
        return values
