# 97a: el inmortal. Voz Orus (short-97v toma 0 frase 1, short-97w toma 0 resto), sonido real de la escena, cama propia
import subprocess,numpy as np,soundfile as sf
from clips import C,D
sr=48000; N=int(D*sr); SFX="/home/claude/zona-gta/motor/sfx/"
def lee(f,a=0,l=None,fx="anull"):
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(a)]+(["-t",str(l)] if l else [])+["-i",f,"-af",fx,"-f","f32le","-ac","2","-ar",str(sr),"-"],capture_output=True).stdout; return np.frombuffer(r,np.float32).reshape(-1,2).copy()
def pon(B,y,t,v=1.,f=.008,g=.03):
    k=min(int(f*sr),len(y)//2); q=min(int(g*sr),len(y)//2); y=y.copy(); y[:k]*=np.linspace(0,1,k)[:,None]; y[-q:]*=np.linspace(1,0,q)[:,None]; i=int(t*sr); n=min(len(y),len(B)-i); B[i:i+n]+=y[:n]*v
V=np.zeros((N+sr,2)); X=np.zeros_like(V); G=np.zeros_like(V); M=np.zeros_like(V); F="highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,atempo="
for src,a,b,t,s in [("voz/0.wav",0,3.36,.05,1.2),("voz2/0.wav",3.8,5.16,2.95,1.15),("voz2/0.wav",5.17,6.95,4.15,1.15),("voz2/0.wav",7.5,8.5,5.52,1.1),("voz2/0.wav",8.7,9.7,6.55,1.12),("voz2/0.wav",10.2,11.98,7.45,1.15),("voz2/0.wav",12.12,13.7,9.02,1.15),("voz2/0.wav",13.88,14.8,10.42,1.1),("voz2/0.wav",15.06,16.75,11.28,1.12),("voz2/0.wav",16.76,18.4,13.42,1.12)]:
    y=lee(src,a,b-a,F+str(s)); y*=.16/np.sqrt((y[np.abs(y[:,0])>.012]**2).mean()); pon(V,y,t)
for i,c in enumerate(C):
    l=(C[i+1][0] if i+1<len(C) else D)-c[0]; pon(G,lee("I.mp4",c[1],l+.03),c[0],1,.01,.03)
G*=.55
s=lambda x,t,v,l=None: pon(X,lee(SFX+x+".mp3",0,l),t,v,.003,.15)
for t in (0.,.6,4.2): s("whoosh",max(0,t-.05),.16)
for t in (5.38,6.2): s("impact",t,.34,.7)
s("impact",9.0,.55,1.0); s("whoosh",8.9,.3)
for t in (10.6,10.82,11.5,11.85,12.2): s("impact",t,.3,.4)
s("whoosh",13.3,.35); s("impact",13.95,.5,1.0); s("pop",13.95,.4); 
z=np.arange(N+sr)/sr; lat=np.zeros(N+sr)        # latido y zumbido hasta que lo tienes encima
bt=[];t=.65;p=.78
while t<8.9: bt+=[t,t+.17]; t+=p; p=max(.42,p*.955)
for b in bt:
    i=int(b*sr); q=np.arange(int(.16*sr))/sr; lat[i:i+len(q)]+=np.sin(2*np.pi*(52+40*np.exp(-q*40))*q)*np.exp(-q*22)*.5
dr=(np.sin(2*np.pi*55*z)+.6*np.sin(2*np.pi*58.3*z)+.35*np.sin(2*np.pi*110.5*z))*.05*np.interp(z,[0,4,8.9,9.0],[.5,.8,1.6,0])
g=np.zeros(N+sr); r=np.random.default_rng(2); B=60/132; k=0                     # percusion de pelea
while 10.3+k*B/2<13.35:
    i=int((10.3+k*B/2)*sr); q=np.arange(int(.2*sr))/sr
    if k%2==0: g[i:i+len(q)]+=np.sin(2*np.pi*(55+90*np.exp(-q*45))*q)*np.exp(-q*16)*.42
    if k%4==2: g[i:i+len(q)]+=r.normal(0,1,len(q))*np.exp(-q*26)*.13
    g[i:i+len(q)//3]+=np.diff(r.normal(0,1,len(q)//3+1))*np.exp(-q[:len(q)//3]*70)*.05; k+=1
M+=np.repeat((lat+dr+g)[:,None],2,1)
e=np.convolve(np.abs(V[::48,0]),np.ones(150)/150,"same"); e=np.interp(np.arange(len(V)),np.arange(len(e))*48,e); du=(1-.55*np.clip(e/.05,0,1))[:,None]; G*=du; M*=(1-.3*np.clip(e/.05,0,1))[:,None]
Z=(V+X+G+M)[:N]*1.0; Z[-int(.02*sr):]*=np.linspace(1,0,int(.02*sr))[:,None]; sf.write("m0.wav",Z,sr)
subprocess.run(["ffmpeg","-y","-v","error","-i","m0.wav","-af","aresample=192000,alimiter=limit=0.72:attack=2:release=60:level=0,aresample=48000","m1.wav"],check=True)
r=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i","m1.wav","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr; L=float(r.split("I:")[-1].split("LUFS")[0]); subprocess.run(["ffmpeg","-y","-v","error","-i","m1.wav","-af",f"volume={-14-L}dB,aresample=192000,alimiter=limit=0.74:attack=2:release=60:level=0,aresample=48000","mezcla.wav"],check=True); print("LUFS antes",L)
