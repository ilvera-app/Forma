"""Anonymous interventions. The caller supplies feedback, never slot names."""
def infer(size,ask,budget):
    required=set()
    unknown=set()
    transcript=[]
    def visit(group):
        if len(transcript)>=budget:
            unknown.update(group)
            return
        preserved=ask(group)
        transcript.append([list(group),preserved])
        if preserved is None:
            unknown.update(group)
        elif not preserved:
            if len(group)==1:
                required.update(group)
            else:
                mid=len(group)//2
                visit(group[:mid])
                visit(group[mid:])
                if not set(group).intersection(required|unknown):
                    unknown.update(group)
    visit(tuple(range(size)))
    return dict(required=sorted(required),unknown=sorted(unknown),questions=transcript)

def scan(size,ask,budget):
    return [i for i in range(min(size,budget)) if ask((i,)) is False]
