import json,subprocess,numpy as np,soundfile as sf
sr=48000; J=json.load(open("t.json")); P=J["w"]; EV=J["ev"]; w=lambda i:P[i][0]; D=int(round(J["fin"]+.10,3)*30)/30; N=int(D*sr); R="/home/claude/zona-gta/motor/"; r=np.random.default_rng(3)
def lee(f,a=0,d=None,fx="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a)]+(["-t",str(d)] if d else [])+["-i",f,"-af",fx,"-f","f32le","-ac","2","-ar",str(sr),"-"],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
X=np.zeros((N+sr*3,2)); M=X.copy(); G=X.copy()
def pon(B,y,t,v=1.,fi=.004,fo=.02):
    y=np.repeat(y[:,None],2,1) if y.ndim==1 else y.copy(); a,b=int(fi*sr),int(fo*sr); y[:a]*=np.linspace(0,1,a)[:,None]; y[-b:]*=np.linspace(1,0,b)[:,None]; i=int(max(0,t)*sr); n=min(len(y),len(B)-i); B[i:i+n]+=y[:n]*v
rm=lambda y:np.sqrt((y[np.abs(y)>.004]**2).mean()); T=lambda d:np.arange(int(d*sr))/sr
def ru(d,lo,hi): n=int(d*sr); F=np.fft.rfft(r.normal(0,1,n)); f=np.fft.rfftfreq(n,1/sr); F*=1/(1+(f/hi)**4)*(1-1/(1+(f/lo)**4)); y=np.fft.irfft(F,n); return y/np.abs(y).max()
def mus(n,a,t0,t1,v,fx="anull",fi=.03,fo=.12): y=lee(R+f"musica_lib/{n}.mp3",a,t1-t0,fx); pon(M,y/rm(y)*.05,t0,v,fi,fo)
def s(n,t,v,d=None,fx="anull"): y=lee(R+f"sfx/{n}.mp3",0,d,fx); pon(X,y/np.abs(y).max(),t,v)
HU=w(106); BA=w(149)-.02; K=w(159)-.1
mus("funny",0,0,EV["llamada"]+.02,1.); mus("awkward",0,w(54)-.05,w(95)-.04,1.); mus("misterio",0,w(95)-.04,w(112)-.06,1.25); mus("hype",0,w(112)-.05,BA,1.25,"highpass=f=45,lowpass=f=2600",.05,.03)
mus("misterio",6,BA+.3,K,.75,fi=.3); mus("funny",0,K,D,1.,fi=.01,fo=.03)
# audio real del juego: la llamada y Mandy
y=lee("src/LRWWFsGFVCI.mp4",140.35,1.88,"highpass=f=110,equalizer=f=3000:t=q:w=1:g=3"); pon(G,y/rm(y)*.10,EV["llamada"]+.04,1.,.03,.08)
y=lee("src/gyGEkYIcpYY.mp4",277.0,2.02,"highpass=f=110,equalizer=f=3000:t=q:w=1:g=3"); pon(G,y/rm(y)*.095,EV["ups"]+.02,1.,.05,.12)
# efectos con motivo
t=w(38)-.05; pon(X,np.sin(2*np.pi*np.cumsum(620-260*T(.35))/sr)*np.exp(-T(.35)*9),t,.10); pon(X,ru(.16,900,7000)*np.exp(-T(.16)*34),t+.32,.22); pon(X,np.sin(2*np.pi*np.cumsum(240-300*T(.3))/sr)*np.exp(-T(.3)*11),t+.33,.22)
t=w(100); pon(X,ru(.35,200,2200)*np.abs(np.sin(2*np.pi*9*T(.35)))*np.exp(-T(.35)*4),t+.05,.12)
t=HU; pon(X,(np.sin(2*np.pi*49*T(1.6))+.5*np.sin(2*np.pi*73.5*T(1.6)))*np.exp(-T(1.6)*2.0),t-.04,.28)
def vib(t):
    for a in(0,.24): z=T(.17); pon(X,(np.sin(2*np.pi*165*z)+.6*np.sign(np.sin(2*np.pi*165*z))*.4+.25*ru(.17,300,2500))*np.minimum(1,z*60),t+a,.13)
    pon(X,np.sin(2*np.pi*1568*T(.25))*np.exp(-T(.25)*16)+.5*np.sin(2*np.pi*2093*T(.25))*np.exp(-T(.25)*14),t+.46,.06)
vib(w(135)+.12); vib(w(145)+.10)
t=w(151)-.10; pon(X,(np.sin(2*np.pi*np.cumsum(58*np.exp(-T(2.2)*.35)+20)/sr))*np.exp(-T(2.2)*1.7),t,.40); pon(X,ru(.5,60,500)*np.exp(-T(.5)*9),t,.16)
for k in range(3): 
    for o,v in((0,.30),(.17,.20)): z=T(.16); pon(X,np.sin(2*np.pi*np.cumsum(66-60*z)/sr)*np.exp(-z*22),t+.55+k*.72+o,v)
V=sf.read("voz_n.wav")[0][:N]; sf.write("vv.wav",V,sr); V=lee("vv.wav",0,None,"equalizer=f=210:t=q:w=1:g=-1.5,equalizer=f=3400:t=q:w=1.2:g=2.5,acompressor=threshold=-21dB:ratio=2.8:attack=6:release=120:makeup=2")[:N]; V=np.pad(V,((0,N-len(V)),(0,0))); V*=.15/rm(V)
e=np.convolve(np.abs(V[::48,0])+np.abs(G[:N][::48,0]),np.ones(180)/180,"same"); d=1-np.clip(np.interp(np.arange(N),np.arange(len(e))*48,e)/.05,0,1)
Z=V+G[:N]*1.35+X[:N]*(.65+.35*d)[:,None]+M[:N]*(.40+.40*d)[:,None]; sf.write("m0.wav",Z*.6,sr,subtype="FLOAT")
def L(f): j=subprocess.run(f"ffmpeg -hide_banner -i {f} -af loudnorm=print_format=json -f null -",shell=True,capture_output=True,text=True).stderr; g=lambda k:float(j.split(f'"{k}" : "')[1].split('"')[0]); return g("input_i"),g("input_tp")
I=L("m0.wav")[0]
for _ in range(3):
    subprocess.run(["ffmpeg","-v","error","-y","-i","m0.wav","-af",f"volume={-14-I}dB,alimiter=limit=0.83:attack=3:release=60:level=0,aresample=48000","final.wav"],check=True); q=L("final.wav")
    if abs(q[0]+14)<.4: break
    I+=q[0]+14
print("lufs,tp",q,"dur",D)
