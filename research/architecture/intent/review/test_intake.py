"""Temporary arithmetic and isolation tests. No human examples are generated or graded."""
from intake import *
from unittest.mock import patch
import unittest

class Tests(unittest.TestCase):
    def test_refusal(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'trial'
            with self.assertRaises(ValueError):split([['']*6],'unit',out)
            text=next(iter(cases()[0].values()))[0][1]
            with self.assertRaises(ValueError):split([['unit',text]+['yes']*4],'unit',out)
            self.assertFalse(out.exists())

    def test_protocol(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'unit'
            rows=[['fixture',secrets.token_hex(18),*vector] for vector in RULE for _ in range(20)]
            pin=split(rows,'unit',path)
            public=path/'requests.json'
            hidden=path/'private.json'
            self.assertTrue(all(set(r)=={'id','request'} for r in get(public)['rows']))
            hidden.rename(path/'unavailable')
            def abstain(items):
                return {row['id']:dict(paired='clarify',plain='clarify') for row in items}
            with patch('intake.forecast',abstain):
                prediction=predict(public,pin)
            (path/'unavailable').rename(hidden)
            report=grade(path,pin,prediction)
            for s in report['scores'].values():
                self.assertFalse(s['numbers_only'])
                self.assertEqual(s['original']['ambiguous'],20)
                self.assertEqual(s['original']['correct'],0)
                self.assertEqual(s['stress']['correct'],0)
            with self.assertRaises(ValueError):grade(path,pin,'wrong')
            with self.assertRaises(ValueError):grade(path,'wrong',prediction)
            with hidden.open('a') as f:f.write(' ')
            with self.assertRaises(ValueError):grade(path,pin,prediction)

    def test_public_reader(self):
        text=next(iter(cases()[0].values()))[0][1]
        answer=forecast([dict(id='prior',request=text)])['prior']
        self.assertEqual(set(answer),{'plain','paired'})
        self.assertEqual(answer['paired'],get(I/'conditional/paired-output.json')['paired'][0]['decision'])

if __name__=='__main__':unittest.main()
