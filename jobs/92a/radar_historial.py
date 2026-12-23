import subprocess,re,json,collections
g=lambda *a:subprocess.run(["git",*a],capture_output=True,text=True).stdout
cs=g("log","origin/main","--format=%H %ad","--date=short","--","jobs/competencia.md").split("\n")
V={}
for l in cs:
    if not l: continue
    h,d=l.split()
    for r in g("show",f"{h}:jobs/competencia.md").splitlines():
        p=[x.strip() for x in r.split(" | ")]
        if len(p)<6 or "youtube.com/shorts/" not in r: continue
        try: v=int(p[0].replace(",",""))
        except: continue
        vid=re.search(r"shorts/([\w-]{11})",r).group(1); m=re.search(r"\(([\d,]+) subs",r)
        if not m: continue
        s=int(m.group(1).replace(",","")); can=r.split(" subs")[0].split(" | ")[-1].rsplit("(",1)[0].strip()
        t=re.sub(r"^.*? subs[^)]*\) \| ","",r).rsplit(" | ",1)[0]
        o=V.get(vid)
        if not o or v>o["v"]: V[vid]=dict(v=v,s=s,c=can,t=t,l=p[3],d=d,first=o["first"] if o else d)
        V[vid]["first"]=min(V[vid]["first"],d)
print(len([c for c in cs if c]),"fotos",len(V),"videos",cs[-2] if cs[-1]=="" else cs[-1])
json.dump(V,open("/tmp/radar.json","w"))
x=[(k,o) for k,o in V.items() if o["s"]<100000 and o["v"]>=1000000 and o["first"]>="2026-12-01"]
print("chicos 1M+ dic:",len(x))
for k,o in sorted(x,key=lambda z:-z[1]["v"]): print(f'{o["v"]/1e6:.1f}M|{o["s"]}|{o["l"]}|{o["first"][5:]}|{o["c"][:18]}|{o["t"][:95]}|{k}')
