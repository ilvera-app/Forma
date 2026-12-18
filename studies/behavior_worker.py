import json,sys
from forma.paths import canonical
from forma.behavior_index import compile_archive


def send(data):
    print(canonical(data).decode(),flush=True)


def ask(x):
    send(dict(query=x))
    return int(input())


if __name__=="__main__":
    setup=json.loads(input())
    index,stats=compile_archive(**setup)
    send(stats)
    for line in sys.stdin:
        send(dict(result=index.answer(json.loads(line),ask)))
