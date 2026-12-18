from fixture import *
# Only the reference process can see the manually prepared effects.
expected=[x.split()[-1].replace('-','') for x in (D/'protocol.md').read_text().splitlines() if "December" not in x and x[:2].isdigit() and x[2]==' ']
assert len(expected)==24
def oracle():
    out=[]
    with tempfile.TemporaryDirectory() as temp:
        db=open_app(Path(temp)/'app.sqlite')
        try:
            initialize(db)
            previous={}
            for n,(name,ops) in enumerate([('initial',[])]+schedule()):
                app.change(db,ops)
                t=start()
                now={k:result(app.render(db,v,False)) for k,v in routes.items()}
                cost=ms(t)
                changed=''.join(k for k in routes if previous.get(k)!=now[k])
                prior=expected[n-1] if n else ''.join(routes)
                print(n,name,changed or '-',round(cost,1),'expected',prior or '-',flush=True)
                out.append(dict(step=n,name=name,changed=changed,expected=prior,answers=now,cost=cost,peak=peak()))
                previous=now
                dump('reference.json',out)
        finally:db.close()
    assert app.original()==app.base
if __name__=='__main__':oracle()

