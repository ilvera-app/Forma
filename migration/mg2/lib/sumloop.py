import re,sys
for f in sys.argv[1:]:
    t=open(f).read(); R=B=W=N=0; k=0
    for m in re.finditer(r'roots (\d+) built (\d+) right (\d+) wrong (\d+)',t): N+=int(m[1]);B+=int(m[2]);R+=int(m[3]);W+=int(m[4]);k+=1
    print(f.split('/')[-1], 'projects',k,'roots',N,'built',B,'right',R,'WRONG',W)
