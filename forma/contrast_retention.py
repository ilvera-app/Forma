"""Challenge specialization by comparing with repeated actions in the proposed model."""
from .procedure_portfolio import Portfolio


def contrasts(m):
    # For each symbol consider replacing its effect by another power of itself.
    # A shortest separating suffix disambiguates destinations with identical visible labels.
    access=m.access
    for a in range(m.width):
        for power in (2,3,4):
            best=None
            for q,x in access.items():
                y=m.transitions[q][a]
                z=y
                for _ in range(power-1):z=m.transitions[z][a]
                if z==y:continue
                suffix=m.difference(m,y,z)
                if suffix is None:continue
                trial=x+(a,)+suffix
                if best is None or len(trial)<len(best):best=trial
            if best:yield best


class Guarded(Portfolio):
    def hypothesize(self,raw,seed):
        for _ in range(3):
            m=super().hypothesize(raw,seed)
            if not m or self.last!="specialized":return m
            if all(raw(x)==m.forecast(x) for x in contrasts(m)):return m
            self.last="compiled"
        return None
