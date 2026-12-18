"""Regression and provenance checks for the research path."""
import unittest
from .induction import *
from . import relations,tables,critic,checkout,verify,coverage,guard_review,induction,reproduce
from .relations import extract


class Tests(unittest.TestCase):
    def setUp(self):
        self.text=("convert should be idempotent\n>>> from lib import convert\n"
                   ">>> convert('A')\n'a' # correct\n>>> convert(convert('A'))\n'b' # wrong\n")
        self.table=("from lib import convert\nclass T:\n"
                    "    def test_change(self):\n        data = (('B', 'b'), ('C','c'))\n"
                    "        for x,y in data:\n            with self.subTest(x=x):\n                self.assertEqual(convert(x),y)\n")

    def test_relation(self):
        law,=extract(self.text)
        self.assertEqual((law.seed,law.wanted,law.observed),("A","a","b"))

    def test_no_invented_contract(self):
        for old,new in (("idempotent","stable"),("correct","unexpected"),("wrong","good"),
                        ("convert(convert","convert(other"),("from lib import","from .lib import")):
            self.assertFalse(extract(self.text.replace(old,new)))
        self.assertFalse(extract(">>> from other import convert\n"+self.text))

    def test_fixture(self):
        law,=extract(self.text)
        records=list(tables.table_calls(self.table,law))
        self.assertEqual([(r["x"],r["y"])for r in records],[("B","b"),("C","c")])

    def test_do_not_guess(self):
        law,=extract(self.text)
        for old,new in (("from lib","from elsewhere"),("data = (","data = generate("),
                        ("in data:","in other:"),("convert(x)","obj.convert(x)"),("convert(x)","convert(foo=x)"),
                        ("self.subTest","self.condition"),("('C','c')","('C',make())")):
            self.assertFalse(list(tables.table_calls(self.table.replace(old,new),law)))

    def test_ownership(self):
        law,=extract(self.text)
        fn="def convert(x):\n    return x"
        with self.assertRaises(ValueError):relations.resolve(law,lambda _:fn)
        with self.assertRaises(ValueError):relations.resolve(law,lambda _:None)

    def test_no_evidence(self):
        self.assertIsNone(checkout.inspect("implement convert",lambda _:None,[])["patch"])

    def test_provenance(self):
        for p,m,k in [("lock",induction,"script"),("coverage",coverage,"source"),
                      ("development",relations,"engine"),("development",reproduce,"runner"),
                      ("developer-checks",verify,"grader"),("guard",guard_review,"source"),
                      ("guard",critic,"critic"),("checkout",tables,"compiler"),("checkout",checkout,"source")]:
            self.assertEqual(read(OUT/(p+".json"))[k],sha(m.__file__))
        self.assertEqual(read(OUT/"lock.json")["predictions"],sha(CACHE/"predictions.json"))
        dev=read(OUT/"development.json")
        self.assertEqual(dev["eligible"],[DEV])
        self.assertEqual(dev["proposal"]["patch"],(OUT/"development.patch").read_text())
        self.assertEqual(read(OUT/"developer-checks.json")["pin"],sha(OUT/"development.json"))
        self.assertIsNone(read(OUT/"checkout.json")["result"]["patch"])


if __name__=="__main__":unittest.main()
