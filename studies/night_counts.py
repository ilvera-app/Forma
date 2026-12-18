from forma.paths import *
from math import comb
from studies import night
def details(name):
 folder=night.OUT/name
 result=read(folder/"comparison.json")
 q=read(folder/"validation.json")
 additional={};success={};counts=[]
 for tag in ("old","student","random"):
  f=HOME/"results"/(name+"-"+tag)
  basic=read(f/"whole.json")
  tough=read(f/"additional.json")
  require(basic["summary"]==result["scores"][tag]and tough["summary"]==result["extended"][tag],"Score changed")
  extra={v["id"]:v["passed"]for v in tough["results"]if "passed"in v}
  additional[tag]=extra
  success[tag]={x["id"]for x in basic["records"]if x.get("solved")}
  require(len(success[tag])==result["scores"][tag]["solved"],"Tally differs")
  counts.append(dict(name=tag,basic=len(success[tag]),wrong=result["scores"][tag]["false"],
      all_later=sum(extra.values()),later_n=len(extra),error=q["score"]["average"][tag]))
 shared=sorted(set.intersection(*(set(xs)for xs in additional.values())))
 for v in counts:v["shared_passes"]=sum(additional[v["name"]][k]for k in shared)
 diff=result["differences"]["old"]
 gained=success["student"]-success["old"];lost=success["old"]-success["student"]
 require(set(diff["gained"])==gained and set(diff["lost"])==lost,"Different wins")
 n=len(gained)+len(lost)
 p=min(1.,2*sum(comb(n,k)for k in range(min(len(gained),len(lost))+1))/(2**n))
 rows=[dict(case=k,**{tag:additional[tag][k]for tag in additional})for k in shared]
 return dict(comparison=sha(folder/"comparison.json"),validation=sha(folder/"validation.json"),cases=counts,
       gained=sorted(gained),lost=sorted(lost),p_two_sided_paired=p,common_cases=rows,common_n=len(shared),
       exact_replay=result["exact_replay"],parent_unchanged=result["unchanged"])
both={k:details(k)for k in ("eight-hours","eight-hours-pool")}
print(seal(night.OUT/"check.json",both))
for k,v in both.items():
 print(k,v["common_n"],v["gained"],v["lost"],v["p_two_sided_paired"],v["cases"])
