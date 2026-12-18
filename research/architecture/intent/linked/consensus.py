"""Compare outcomes for a particular record window before attaching any identity."""
from binding import inspect_window, digest


def outcomes(codes,card,mapping,rows):
    # No class majority. A single supported counterexample can defeat an identity.
    selected=codes['joint-cross']
    challengers=sorted({code for code in codes.values() if code})
    table={str(c):inspect_window(c,card,mapping,rows) for c in challengers}
    candidates=set(table.values())
    link=table.get(str(selected)) if selected and len(candidates)==1 else None
    return dict(candidate=link,conditional=table,disputed=len(candidates)>1,permission=None)


def seal(context,codes,card,mapping,rows):
    if not all(context.get(key) for key in ('revision','project','request','user')):
        raise ValueError('incomplete provenance')
    return dict(snapshot=digest([context,codes,card,mapping,rows]),**outcomes(codes,card,mapping,rows))
