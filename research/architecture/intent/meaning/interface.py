import re
WIDTHS=(5,3,3,3,3)
def tokens(names,focus,turn,entity):
    # Lexical boundaries and manifest identity only. No action vocabulary.
    lookup={name.casefold():('SELF' if entity==j else 'OTHER') for j,name in enumerate(names)}
    words=re.findall(r"[\w]+(?:['’]\w+)?|[^\w\s]",turn.casefold())
    return [('IN' if focus==entity else 'OUT')]+[lookup.get(w,w) for w in words]
