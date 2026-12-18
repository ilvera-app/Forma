from focus import build,holdout
if __name__=='__main__':
    rows=holdout()
    for repo in sorted({r[0] for r in rows}):
        build(repo,[r for r in rows if r[0]==repo])
