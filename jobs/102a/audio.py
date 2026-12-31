import numpy as np,subprocess,edita as E
from cortes import L,S,ini,FPS
SR=48000;M="/home/claude/zona-gta/motor/";T=E.N/FPS;N=int(T*SR)
def rd(f,a=0,d=None,af="anull"):
    c=f"ffmpeg -nostdin -v error -ss {a} "+(f"-t {d} " if d else "")+f"-i {f} -af {af} -ar {SR} -ac 2 -f f32le -"
    return np.frombuffer(subprocess.run(c,shell=True,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
o=np.zeros((N,2),np.float32);mu=np.zeros((N,2),np.float32)
def put(b,x,t,g=1,fi=.006,fo=.03):
    a=max(0,int(t*SR));x=x[:max(0,N-a)].copy();n=len(x)
    if n<20:return
    e=np.ones(n);k=min(int(fi*SR),n//2);e[:k]=np.linspace(0,1,k);k=min(int(fo*SR),n//2);e[-k:]*=np.linspace(1,0,k);b[a:a+n]+=x*e[:,None]*g
def niv(x,db):
    w=int(.3*SR);r=max([np.sqrt((x[i:i+w]**2).mean()) for i in range(0,max(1,len(x)-w),w//3)] or [1e-3]);return x*(10**(db/20)/max(r,1e-4))
for (c,a,b,v,_),i in zip(S,ini): put(o,niv(rd(c+".mov",a,b-a,"highpass=f=50" if v==1 else f"highpass=f=50,atempo={v}"),-17),i/FPS,1,.012,.35 if i==ini[-1] else .04)
hy=rd(M+"musica_lib/hype.mp3")
m0=niv(hy[int(13*SR):int(13*SR)+N],-23.5).copy();g=np.sqrt((hy[int(13*SR):int(13*SR)+N]**2).mean())
k=int(.6*SR);pre=hy[int(13*SR)-k:int(13*SR)]*(np.sqrt((m0**2).mean())/g);r=np.linspace(0,1,k)[:,None];m0[-k:]=m0[-k:]*np.sqrt(1-r)+pre*np.sqrt(r)   # la musica empalma con su propio inicio
mu[:len(m0)]=m0
# la musica baja un momento con cada golpe
en=np.ones(N)
for i,g in E.imp:
    a=int(i/FPS*SR);k=int(.35*SR);en[a:a+k]=np.minimum(en[a:a+k],np.linspace(.45,1,len(en[a:a+k])))
o+=mu*en[:,None]
for i in(E.x1,E.x2):        # todo baja para que se oiga la X
    p=int(i/FPS*SR);d=int(.44*SR);f=int(.03*SR);v=np.full(d,.28);v[:f]=np.linspace(1,.28,f);v[-f:]=np.linspace(.28,1,f);o[p:p+d]*=v[:,None]
x=lambda n:rd(M+f"sfx/{n}.mp3")
for (i,g),db in zip(E.imp,(-16,-19,-17,-18,-17)): put(o,niv(x("boom" if g>=30 else "impact"),db),i/FPS)
def buzz():
    t=np.arange(int(.42*SR))/SR;s=np.sign(np.sin(2*np.pi*155*t))*.5+np.sign(np.sin(2*np.pi*207*t))*.3
    k=np.ones(240)/240;s=np.convolve(s,np.hanning(25)/np.hanning(25).sum(),"same");s[int(.16*SR):int(.22*SR)]*=.05;return np.stack([s,s],1).astype(np.float32)
for i in(E.x1,E.x2): put(o,niv(buzz(),-17),i/FPS)
for i in(E.g2,E.g3): put(o,niv(x("whoosh"),-19),i/FPS-.12)
put(o,niv(x("pop"),-18),30/FPS);put(o,niv(x("pop"),-17),(E.N-34)/FPS)
open("a.raw","wb").write((o*.75).astype(np.float32).tobytes())
subprocess.run(f"ffmpeg -nostdin -v error -y -f f32le -ar {SR} -ac 2 -i a.raw -af alimiter=limit=0.88:level=0,loudnorm=I=-14:TP=-1.2:LRA=9 -ar {SR} final.wav",shell=True)
s=SR//2;print([round(float(20*np.log10(np.sqrt((o[i:i+s]**2).mean())+1e-9))) for i in range(0,N-s,s)])
