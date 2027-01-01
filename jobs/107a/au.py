import sys,subprocess,numpy as np,soundfile as sf,librosa
sys.argv=["ed.py","x",sys.argv[1]]+sys.argv[2:];import ed
C,CUT,TOT=ed.C,ed.CUT,ed.TOT;s=48000;N=int(TOT*s);X=np.zeros((N,2));rng=np.random.default_rng(5)
def put(B,x,t,g=1.,pan=0.):
    x=np.asarray(x,float);x=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1) if x.ndim==1 else x
    i=int(t*s);
    if i<0:x=x[-i:];i=0
    k=min(len(x),N-i);B[i:i+k]+=x[:k]*g
def T(d):return np.arange(int(d*s))/s
def noise(d,lo,hi):
    from scipy.signal import butter,sosfilt;return sosfilt(butter(3,[lo,hi],"band",fs=s,output="sos"),rng.normal(size=int(d*s)))
def golpe(d=1.1,f=52):t=T(d);return np.tanh(2.2*np.sin(2*np.pi*(f*t+30*(1-np.exp(-t*22))/22*2))*np.exp(-t*4.2))*.8+noise(d,90,900)*np.exp(-t*26)*.5
def tic(f=2600):t=T(.05);return (np.sin(2*np.pi*f*t)*.5+noise(.05,1800,7000)*.5)*np.exp(-t*130)
def sube(d):t=T(d);return noise(d,400,5200)*(t/d)**2.6*.5
def barrido(d=.4):t=T(d);return noise(d,300,4200)*np.sin(np.pi*t/d)**2*.5
def blip(f):t=T(.16);return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*24)*np.minimum(1,t*300)*.5
def apaga():t=T(.35);return np.sin(2*np.pi*(900*np.exp(-t*9)+60)*t)*np.exp(-t*10)*.5+noise(.35,1000,6000)*np.exp(-t*60)*.4
def prende():t=T(.5);return (np.sin(2*np.pi*120*t)*.35+np.sin(2*np.pi*240*t)*.15)*np.minimum(1,t*30)*np.exp(-t*4)+noise(.5,2000,8000)*np.exp(-t*45)*.5
def puerta():t=T(.9);return noise(.9,70,1400)*np.exp(-t*13)*1.3+np.sin(2*np.pi*88*t)*np.exp(-t*11)*.8+sum(np.sin(2*np.pi*f*t)*np.exp(-t*7) for f in(523,811,1190))*.09
def aire(d,lo=120,hi=700):x=noise(d,lo,hi);return x*np.minimum(1,np.minimum(T(d)/.25,(d-T(d))/.25)).clip(0,1)
def eq(f,a,d,g):
    y=subprocess.run(f"ffmpeg -v error -ss {a} -t {d} -i {f} -af equalizer=f=90:t=q:w=1:g=-3,equalizer=f=900:t=q:w=.6:g=7,treble=g=5:f=3000,loudnorm=I={g}:TP=-3,aresample=48000 -f f32le -ac 2 -".split(),capture_output=True).stdout
    return np.frombuffer(y,np.float32).reshape(-1,2).astype(float)
def env(x,i=.02,o=.06):n=len(x);e=np.ones(n);a,b=int(i*s),int(o*s);e[:a]=np.linspace(0,1,a);e[-b:]*=np.linspace(1,0,b);return x*e[:,None]
CR="mus_XgBPZ68L6TE.wav";LD="mus_0VN3LBHQ9SE.wav"
MU=np.zeros((N,2));p=C["pero"]-.18;tv=C["tv"]+.05;lo=C["lo"]-.06;yl=C["ylo"]-.04;c2=C["c2"]-.06;fin=C["salio"]-.34
full=eq(CR,20,TOT+2,-19)
def m(a,b,g,i=.02,o=.06):put(MU,env(full[int(a*s):int(b*s)],i,o),a,g)
m(0,p,1,.01,.05);m(tv,C["se"]-.05,.85,.35,.05);m(C["se"]-.05,lo,1.15,.01,.03);put(MU,env(eq(LD,230,c2-yl+.3,-21),.15,.25),yl,.9);m(c2,C["y4"]-.06,1.15,.02,.08);m(C["y4"]-.06,fin,.7,.05,.25)
V,_=sf.read(ed.V+".wav");v=np.zeros(N);v[:min(N,len(V))]=V[:N]
e=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,"same"));du=1-.52*np.clip(e/.05,0,1);du=np.convolve(du,np.ones(7200)/7200,"same");MU*=du[:,None]
FX=np.zeros((N,2));put(FX,golpe(),0,.55)
put(FX,barrido(.3),CUT[2]-.15,.35,-.3);put(FX,golpe(.7,60),CUT[3],.35);put(FX,apaga(),C["quito"]+.2,.8);put(FX,golpe(.6,48),C["quito"]+.2,.35);put(FX,barrido(.3),CUT[5]-.15,.25,.3)
put(FX,aire(C["le"]-CUT[6]),CUT[6],.055);h=T(CUT[7]-CUT[6]);put(FX,(np.sin(2*np.pi*120*h)+.5*np.sin(2*np.pi*240*h))*np.minimum(1,(h[-1]-h)/.1),CUT[6],.022)
nz=C["fire"]-.12-CUT[7];put(FX,noise(nz,1200,7500)*np.minimum(1,T(nz)*40),CUT[7],.085);put(FX,prende(),C["fire"]-.12,.7);put(FX,barrido(.5),C["entro"],.45)
for k,f in(("fire",660),("tecl",784),("raton",988)):put(FX,blip(f),C[k],.55)
put(FX,golpe(1.2,46),C["rock"]-.02,.75);put(FX,sube(max(.3,C["se"]-C["rock"]-.15)),C["rock"]+.1,.35)
put(FX,barrido(.9),C["se"]-.1,.6)
for j in range(14):put(FX,tic(1500+70*j),C["se"]+(C["nov"]+.45-C["se"])*(j/14)**.8,.22,(-1)**j*.5)
t=C["h24"]-.02;put(FX,golpe(.9,50),t,.6);k=0
while t<lo-.05:put(FX,tic(2300 if k%2 else 1700),t,.75,.15*(-1)**k);u=(t-C["h24"])/(lo-C["h24"]);t+=.30*(1-.68*u);k+=1
put(FX,sube(lo-C["para"]+.1),C["para"]-.1,.5)
put(FX,golpe(.9,58),lo+.02,.9);put(FX,puerta(),lo+.03,.9);put(FX,noise(.6,200,3000)*np.exp(-T(.6)*6),lo+.12,.22)
put(FX,golpe(.6,54),CUT[10],.4);put(FX,puerta(),C["ylo"]+.55,.75);put(FX,aire(CUT[13]-CUT[11],200,1200),CUT[11],.05)
put(FX,golpe(1,50),CUT[13],.5);put(FX,golpe(1.4,44),CUT[15],.65);put(FX,aire(CUT[17]-CUT[16]-.1,150,900),CUT[16],.07);put(FX,puerta(),C["salio"]-.30,.45);put(FX,golpe(1.3,42),C["salio"]-.04,.8)
X=v[:,None]*1.0+MU*.62+FX*.34;sf.write("mix.wav",X,s);sf.write("mus.wav",MU*.62,s);sf.write("fx.wav",FX*.34,s)
print("LUFS voz/mus",[round(20*np.log10(np.sqrt((a[a!=0]**2).mean())+1e-9),1) for a in(v,MU*.62,FX*.34)])
