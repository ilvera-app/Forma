from .common_sources import *
from forma import unified_trial as demo
def main():
    folder=HOME/"examples/ferry";query="Calculate the total charge for a wait at the given rate."
    result=demo.run(folder,query)
    print(result["status"],result.get("function"),result.get("reason"))
    hold=demo.run(folder,query,["ferry/fees.py"])
    require(hold["status"]=="hold"and "function"not in hold,"Protection failed")
    print(seal(OUT/"demo.json",dict(code=sha(demo.__file__),script=sha(__file__),test=result,protected=hold)))
if __name__=="__main__":main()
