"""Unscored smoke runs through the actual preview path, including exported histories."""
from forma.horizon import preview
from forma.horizon_policy import Policy
from studies.horizon_assess import *


def smoke():
    ready()
    examples=[
        ("crossing","Fix fare and handling.",("fares/tickets.py","tests/test_prices.py")),
        ("depot","Fix storage_charge.",()),
        ("ferry","Fix billable and charge to calculate the correct cost.",()),
        ("kiln","Fix packing_time to match the recorded batches.",()),
        ("routes","Build the route label using the third field, a slash, and the first field.",()),
        ("stockroom","Fix units_received to count delivered units.",()),
        ("warehouse","Fix storage_charge.",())]
    policy=Policy(WEIGHTS)
    records=[]
    for project,request,protected in examples:
        for mode,model in [("adaptive",None),("trained",policy)]:
            root=HOME/"examples"/project
            result=dict(example=project,request=request,mode=mode,protected=protected)
            try:
                path,record=preview(root,request,protected,model)
                f=path/"result/proposal.patch"
                diff=f.read_text()if f.exists()else ""
                result.update(record,patch=diff,folder=path.relative_to(HOME).as_posix())
            except Exception as e:
                result.update(status="error",error=str(e)[:250])
            require(all("+++ b/"+p not in result.get("patch","")for p in protected),"Protected change")
            print(project,mode,result["status"],flush=True)
            records.append(result)
    seal(OUT/"examples.json",dict(source=sha(__file__),weights=sha(WEIGHTS),unscored=True,records=records))


if __name__=="__main__":smoke()
