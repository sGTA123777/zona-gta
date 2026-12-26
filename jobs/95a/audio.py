# 95a: la llamada a Catalina. Voces short-95v (0/1 narrador, 3/5 Catalina, 7 Jason), música propia y tonos de teléfono hechos aquí
import mido,random,subprocess,numpy as np,soundfile as sf,glob
from scipy.signal import butter,sosfilt
sr=48000; D=19.9; N=int(D*sr); SFX="/home/claude/zona-gta/motor/sfx/"
def lee(f,a=0,l=None,fx="anull"):
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(a)]+(["-t",str(l)] if l else [])+["-i",f,"-af",fx,"-f","f32le","-ac","2","-ar",str(sr),"-"],capture_output=True).stdout; return np.frombuffer(r,np.float32).reshape(-1,2).copy()
def pon(B,y,t,v=1.,f=.008,g=.03):
    k=min(int(f*sr),len(y)//2); q=min(int(g*sr),len(y)//2); y=y.copy(); y[:k]*=np.linspace(0,1,k)[:,None]; y[-q:]*=np.linspace(1,0,q)[:,None]; i=int(t*sr); n=min(len(y),len(B)-i); B[i:i+n]+=y[:n]*v
C=",highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2"; TEL=",highpass=f=330,lowpass=f=3300,acompressor=threshold=-22dB:ratio=4:attack=4:release=80:makeup=3"
BUZ=",highpass=f=500,lowpass=f=2400,aecho=0.8:0.6:35:0.25,acompressor=threshold=-24dB:ratio=5:attack=3:release=80:makeup=3"
# archivo, de, a, en, velocidad, telefono, sincroniza
L=[("0",0,3.14,0,1.07,0),("0",3.70,4.82,3.0,1.06,0),
   ("3",.94,2.05,4.5,1.06,1),("7",0,.9,5.55,1.05,0),("7",1.04,1.65,6.33,1.05,0),("7",2.06,2.97,6.92,1.03,0),
   ("3",2.84,3.64,7.87,1.03,1),("3",5.86,7.16,9.0,1.04,1),("7",9.2,9.7,10.55,1.0,0),
   ("3",7.66,7.99,11.12,1.0,1),("3",8.48,10.14,11.45,1.06,1),("3",10.49,10.77,13.05,1.0,1),
   ("1",7.82,8.8,13.6,1.05,0),("1",9.34,10.68,14.62,1.05,0),("5",0,1.5,16.12,1.12,2),("5",1.52,3.14,17.43,1.12,2),("5",3.22,4.36,18.85,1.1,2)]
V=np.zeros((N+sr,2)); X=np.zeros_like(V); M=np.zeros_like(V)
for f,a,b,t,vel,tel in L:
    y=lee(f"voz/{f}.wav",a,b-a,f"atempo={vel}"+(TEL if tel==1 else BUZ if tel else C)); y*=(.15 if tel else .16)/np.sqrt((y[np.abs(y[:,0])>.012]**2).mean()); pon(V,y,t)
q=lambda d:np.arange(int(d*sr))/sr
tono=lambda fs,d,v:np.repeat((sum(np.sin(2*np.pi*f*q(d)) for f in fs)*v/len(fs))[:,None],2,1)
pon(X,tono((440,480),.42,.13),4.0,1,.02,.03)                       # timbre
for i in range(2): pon(X,tono((425,),.11,.13),13.34+i*.15,1,.005,.01)      # colgó
pon(X,tono((1000,),.2,.17),15.9,1,.005,.01)                    # buzón
s=lambda x,t,v,l=None: pon(X,lee(SFX+x+".mp3",0,l),t,v,.003,.15)
s("pop",.38,.25); s("whoosh",4.4,.2); s("impact",14.68,.32,.9); s("scratch",10.42,.3,.4)
# música: bossa cursi de elevador; se corta cuando dice "No" y cuando aparece Lucia
random.seed(5); TB=480; B=60/126; EV=[]; n=lambda c,m,t,d,v:(EV.append((t,1,c,m,int(v))),EV.append((t+d,0,c,m,0)))
AC=[(48,(64,67,71)),(45,(64,67,72)),(50,(65,69,72)),(43,(65,69,71))]; k=0; TF=14.6
while k*2*B<TF:
    r,a=AC[k%4]; t=k*2*B
    n(1,r-12,t,.4,84); n(1,r-5,t+B*1.5,.2,66)
    for u in (0,.75,1.5): [n(0,m,t+u*B,.18,48) for m in a]
    for u in range(4): n(9,42,t+u*B/2,.05,22+8*(u%2))
    n(9,37,t+B,.05,38); k+=1
me=[(0,76),(1,74),(1.5,72),(2.5,71),(3,72),(4,69),(5.5,71),(6,72),(7,74)]
for v in range(4):
    for a,m in me:
        if (v*8+a)*B<TF: n(2,m,(v*8+a)*B,.32,58)
mid=mido.MidiFile(ticks_per_beat=TB); tr=mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo",tempo=int(B*1e6)))
for c,p in {0:24,1:32,2:11}.items(): tr.append(mido.Message("program_change",channel=c,program=p))
u=0
for t,o,c,m,v in sorted(EV): x=int(round(t/B*TB)); tr.append(mido.Message("note_on" if o else "note_off",channel=c,note=m,velocity=v,time=max(0,x-u))); u=max(u,x)
mid.save("m.mid"); SFn=[f for f in glob.glob("/usr/share/sounds/sf2/*.sf2")+glob.glob("/usr/share/soundfonts/*")][0]
subprocess.run(["fluidsynth","-ni","-q","-g","0.6","-r",str(sr),"-F","musica.wav",SFn,"m.mid"],check=True)
m=lee("musica.wav")[:N]; z=np.arange(len(m))/sr; m*=np.interp(z,[0,10.4,10.45,11.05,11.12,14.55,14.62,19.9],[1,1,0,0,1,1,0,0])[:,None]; M[:len(m)]=m; M*=.052/np.sqrt((M[:int(10*sr)]**2).mean())
e=np.convolve(np.abs(V[::48,0]),np.ones(150)/150,"same"); e=np.interp(np.arange(len(V)),np.arange(len(e))*48,e); M*=(1-.45*np.clip(e/.05,0,1))[:,None]
Z=(V+X+M)[:N]; Z*=.89/max(.89,np.abs(Z).max()); Z[-int(.02*sr):]*=np.linspace(1,0,int(.02*sr))[:,None]; sf.write("mezcla.wav",Z,sr); print("ok")
