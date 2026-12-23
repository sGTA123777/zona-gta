import sys,os; sys.path.insert(0,'/home/claude/zb/motor/animar'); os.chdir('/tmp/k3')
import numpy as np, humano as h
D=h.D_; V=D["V"]; F,g=D["F"],D["g"]; b=h.GN.index("body"); P=h.conv(V.copy()+h.target("cau-male-young")) if True else V
Fb=F[g==b]; print(P[:13380].min(0),P[:13380].max(0))
H=P[:13380,2].max()-P[:13380,2].min(); z=(P[:,2]-P[:13380,2].min())/H; hd=(z>.88)&(np.arange(len(P))<13380); xm=P[hd,0].max(); w=np.where(hd&(P[:,0]>.86*xm)&(z<.965))[0]; print(len(w),P[w].min(0),P[w].max(0),xm)
s=set(w.tolist())
for _ in range(1): s|={int(v) for f in Fb if any(int(v) in s for v in f) for v in f}
fs=[f for f in Fb if all(int(v) in s for v in f)]; ids=sorted({int(v) for f in fs for v in f}); m={v:i for i,v in enumerate(ids)}
Q=P[ids]; print(len(ids),Q.min(0),Q.max(0)); np.savez('oreja.npz',V=Q,F=np.array([[m[int(v)] for v in f] for f in fs]),H=H)
