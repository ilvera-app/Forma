"""Reproduce the first locked predictions without rewriting any trial output."""
from bench_native import D,evaluate
from pathlib import Path
import tempfile,json


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        evaluate(D,'changesets.txt','dispatch.txt',folder)
        for key in ('native-predictions.json','native-results.json'):
            before=json.loads((D/key).read_text())
            after=json.loads((folder/key).read_text())
            for ignored in ('p95_ms','peak_mib'):
                before.pop(ignored,None)
                after.pop(ignored,None)
            assert before==after
        print('Native predictions and grades match.')
