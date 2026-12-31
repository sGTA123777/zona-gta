import sys,re; sys.path.insert(0,"/home/claude/zona-gta/motor"); from asr import transcribe
for p in sys.argv[1:]:
    t,k,s=transcribe(p); o="";w=[]
    for a,b in zip(k,s):
        if a.startswith(" ") or not w: w.append([b,a.strip()])
        else: w[-1][1]+=a
    L=[];
    for b,x in w:
        if not L or b-L[-1][2]>.9 or L[-1][1][-1:] in ".?!": L.append([b,x,b])
        else: L[-1][1]+=" "+x; L[-1][2]=b
    print("##",p); [print(f"{a:.1f} {x}") for a,x,_ in L]
