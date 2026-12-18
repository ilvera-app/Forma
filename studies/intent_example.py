"""Replay a saved report through the public entry point and verify its frozen intent digest."""
import argparse,json,warnings
from intent_core.__main__ import preview
from intent_core.project import corpus,tree,STORE,OUT
from forma.paths import read,require


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index",type=int,nargs="?",default=56)
    i=parser.parse_args().index
    rows,p=corpus("holdout")
    require(0<=i<len(rows),"Use a zero-based issue index")
    row=rows[i]
    files=tree(row,STORE/"public",p["stores"][row["repo"]][0])
    result=preview(files,row["brief"])
    old=read(OUT/"holdout/scores.json")["ledger"][i]
    require(old["uid"]==row["uid"] and result["semantic_digest"]==old["graph"],"Intent changed")
    print(json.dumps(dict(issue=row["uid"],before=result,recorded_grade=old["arms"]["combined"]),indent=2))


if __name__=="__main__":
    warnings.simplefilter("ignore")
    main()
