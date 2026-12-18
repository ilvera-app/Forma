from .discovery_sources import *
if __name__=="__main__":
    pin=read(OUT/"tables.json")
    require(sha(LOCAL/"t-initial.json")==read(OUT/"t-initial.json")["results"],"Unfrozen")
    require(sha(LOCAL/"t-test.json")==pin["test"]and sha(LOCAL/"t-queries.json")==pin["queries"],"Changed evidence")
    calls=read(LOCAL/"t-queries.json");test=read(LOCAL/"t-test.json")
    answers={}
    for i,plan in read(LOCAL/"t-initial.json").items():
        j=plan["expanded"]["question"]
        if j is None:continue
        require(0<=j<len(calls[i])<len(test[i])and calls[i][j]==test[i][j][0],"Ineligible")
        answers[i]=test[i][j]
    print(len(answers),seal(OUT/"t-response.json",dict(script=sha(__file__),plan=sha(OUT/"t-initial.json"),
           replies=seal(LOCAL/"t-response.json",answers))))
