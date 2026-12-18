"""Paired worlds can be indistinguishable when coverage is falsely asserted."""
from witness import D,probe,json

def main():
    outcomes=[]
    for case in json.loads((D/'signals.json').read_text()):
        table=case['table']
        truth=case['truth']
        read=lambda k,i:(str(i),table[truth][k])
        baseline,log,_=probe(table,read,complete=True,max_errors=1)
        # A ninth explanation produces identical observations on every available probe.
        hidden=table+[table[truth][:]]
        explicit,_,_=probe(hidden,read,complete=True,max_errors=1)
        unknown,trace,_=probe(table,read,complete=False,max_errors=1)
        assert unknown is None and not trace and explicit is None
        outcomes.append(baseline is not None)
    print(sum(outcomes),'wrong identifications if the hidden ninth cause is true and coverage is misdeclared.')
    (D/'limits.json').write_text(json.dumps(dict(cases=len(outcomes),wrong_if_coverage_false=sum(outcomes),
                                                asserted_when_coverage_unknown=0,asserted_when_duplicate_visible=0),indent=2))
if __name__=='__main__':main()
