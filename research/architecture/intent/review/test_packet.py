"""Check blinding and digest changes without inventing or submitting any judgments."""
from packet import *
import unittest,tempfile

class Review(unittest.TestCase):
    def test_blind(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            src=root/'samples'
            src.mkdir()
            cohort=root/'cohort.json'
            trial=root/'test'
            rows=[]
            for i in range(60):
                visual=i%2==1
                pair=['item'+str(2*i+j) for j in (0,1)]
                if visual:
                    for p in pair:(src/p).write_text('fixture '+p)
                rows.append(dict(id=str(i),project=str(i%6),brief='test',kind='visual' if visual else 'code',
                                 outside_style=visual,alternatives=pair,model=dict.fromkeys(taste.axes,0),
                                 convention=1,popularity=0))
            cohort.write_bytes(taste.record(dict(cases=rows,model_digest='fixture only',training_projects=[])))
            pin=freeze(cohort,src,trial)
            out=trial/'public'
            self.assertFalse((out/'private.json').exists())
            for row in load(out/'blind.json'):self.assertEqual(set(row),{'A','B','token','kind','brief'})
            with self.assertRaisesRegex(ValueError,'human provenance'):
                score(cohort,trial,out/'blank.json',pin)
            (out/'item2').write_text('changed')
            with self.assertRaisesRegex(ValueError,'changed review packet'):
                score(cohort,trial,out/'blank.json',pin)

if __name__=='__main__':unittest.main()
