import numpy as np,subprocess,edita as E
from cortes import L,S
SR=48000;F=E.FPS;M="/home/claude/zona-gta/motor/";T=E.N/F;N=int(T*SR)
def rd(f,a=0,d=None,af="anull"):
    c=f"ffmpeg -nostdin -v error -ss {a} "+(f"-t {d} " if d else "")+f"-i {f} -af {af} -ar {SR} -ac 2 -f f32le -"
    return np.frombuffer(subprocess.run(c,shell=True,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
B={k:np.zeros((N,2),np.float32) for k in("juego","mus","fx")}
def put(b,x,t,g=1,fi=.005,fo=.03):
    a=int(t*SR);x=x[:max(0,N-a)].copy();n=len(x)
    if n<20:return
    e=np.ones(n);k=min(int(fi*SR),n//2);e[:k]=np.linspace(0,1,k);k=min(int(fo*SR),n//2);e[-k:]*=np.linspace(1,0,k);B[b][a:a+n]+=x*e[:,None]*g
def niv(x,db):   # normaliza por RMS del tramo mas fuerte (0.3 s)
    w=int(.3*SR);r=max([np.sqrt((x[i:i+w]**2).mean()) for i in range(0,max(1,len(x)-w),w//3)] or [1e-3]);return x*(10**(db/20)/max(r,1e-4))
RAW="/home/claude/s101/moto_raw.mov"
ini={"moto":E.A_moto,"vuelo":E.A_vuelo,"para":E.A_para,"pie":E.A_pie}
for n,a,b,v in S: put("juego",niv(rd(RAW,a,b-a,"highpass=f=60" if v==1 else f"highpass=f=60,atempo={v}"),{"moto":-17,"vuelo":-19,"para":-23,"pie":-25}[n]),ini[n]/F,1,.01,.05)
tm=E.t_msg/F;tv=E.t_voy/F;tb=E.A_moto/F
hy=rd(M+"musica_lib/hype.mp3");r=[np.sqrt((hy[i:i+SR//2]**2).mean()) for i in range(0,len(hy)-SR//2,SR//4)]
m0=niv(hy[int((13-tb)*SR):int((13+tm+.6)*SR)],-17)   # suena tapada con Lucia y se abre al salir la moto
import scipy.signal as sg
lp=sg.sosfilt(sg.butter(4,420,fs=SR,output="sos"),m0,axis=0).astype(np.float32);mz=np.clip((np.arange(len(m0))/SR-tb+.04)/.05,0,1)[:,None];m1=lp*1.0*(1-mz)+m0*mz
d=.42;t0=int((tm-.10)*SR);nd=int(d*SR);u=np.linspace(0,1,nd);pos=t0+np.cumsum((1-u)**1.3)   # freno de cinta
fr=np.stack([np.interp(pos,np.arange(len(m1)),m1[:,c]) for c in(0,1)],1)*(1-u**4)[:,None]
put("mus",np.concatenate([m1[:t0],fr.astype(np.float32)]),0,1,.03,.01)
tr=rd(M+"musica_lib/triste.mp3");e=np.array([np.sqrt((tr[i:i+SR//4]**2).mean()) for i in range(0,len(tr)-SR*4,SR//8)]);k=int(np.argmax(e>.5*e.max()));print("triste desde",k/8)
put("mus",niv(tr[int(k/8*SR):int((k/8+T-tm-.34)*SR)],-17),tm+.34,1,.10,.35)
x=lambda n:rd(M+f"sfx/{n}.mp3")
put("fx",niv(x("pop"),-17),0.0);put("fx",niv(x("pop"),-16),tv);put("fx",niv(x("pop"),-17),E.t_casi/F)
put("fx",niv(x("whoosh"),-20),tb-.12)
put("fx",niv(x("impact"),-17),(E.A_vuelo-1)/F);put("fx",niv(x("whoosh"),-20),E.A_vuelo/F+.35);put("fx",niv(x("impact"),-15.5),E.CAE/F)
put("fx",niv(x("ding"),-18),tm+.02)
o=sum(B.values());open("a.raw","wb").write((o*.8).astype(np.float32).tobytes())
subprocess.run(f"ffmpeg -nostdin -v error -y -f f32le -ar {SR} -ac 2 -i a.raw -af alimiter=limit=0.85:level=0,loudnorm=I=-14:TP=-1.2:LRA=9 -ar {SR} final.wav",shell=True)
