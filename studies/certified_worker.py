import json,sys
from forma.paths import canonical
from forma.certified_index import Certified


def send(data):
    print(canonical(data).decode(),flush=True)


def ask(x):
    send(dict(query=x))
    return json.loads(input())


if __name__=="__main__":
    setup=json.loads(input())
    index=Certified(**setup)
    stats=index.stats
    send(stats)
    for line in sys.stdin:
        send(dict(result=index.answer(json.loads(line),ask)))
