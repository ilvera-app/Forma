from .focus_data import *
from forma.transfer import language,phrase
from .cross_descriptions import strings

def features(i):
    project=list(PINS)[i]
    require(read(OUT/"data.json")["roles"]==sha(LOCAL/"roles.json"),"Changed roles")
    model=language()
    signals={}
    for name,description,_ in read(LOCAL/"roles.json")[project]:
        for s in strings(snake(name),description):
            if key(s)not in signals:signals[key(s)]=phrase(s,model).tolist()
    print(project,len(signals),seal(LOCAL/f"signals-{i}.json",signals))
if __name__=="__main__":features(int(sys.argv[1]))
