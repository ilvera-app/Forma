"""Reusable outcome rehearsal. Payloads and motor actions belong to the caller."""
from collections import deque


class Rehearsal:
    def __init__(self, records=(), capacity=4096):
        self.records=deque(records,maxlen=capacity)

    def remember(self,payload):
        self.records.append(payload)

    def select(self,character,rng,limit,diagnose):
        # Rank a small random tournament on current predictions. Familiar
        # examples stop winning priority when the learner resolves its error.
        n=min(limit,len(self.records))
        if not n:
            return []
        indices=rng.choice(len(self.records),size=min(3*n,len(self.records)),replace=False)
        pool=[self.records[int(i)] for i in indices]
        signals=diagnose(pool)
        pending=[dict(id=i,cost=1.,**signal) for i,signal in enumerate(signals)]
        if len(pending)!=len(pool):
            raise ValueError("Missing rehearsal diagnostics")
        ranked=character.intentions(pending)
        # Keep a random share for retention and to avoid chasing only outliers.
        top=max(1,int(n*(.45+.4*character.control()["reflection"])))
        selected=ranked[:top]
        if n>top:
            selected.extend(ranked[int(i)] for i in rng.choice(range(top,len(ranked)),n-top,replace=False))
        return [pool[item["id"]] for item in selected]
