# 94a: narración (Orus, tomas de short-94v), voces reales del juego en dos remates, música original y efectos
import mido,random,subprocess,numpy as np,soundfile as sf,glob,sys
sr=48000; D=17.65; N=int(D*sr); SFX="/home/claude/zona-gta/motor/sfx/"
def lee(f,a=0,l=None,fx="anull"):
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(a)]+(["-t",str(l)] if l else [])+["-i",f,"-af",fx,"-f","f32le","-ac","2","-ar",str(sr),"-"],capture_output=True).stdout; return np.frombuffer(r,np.float32).reshape(-1,2).copy()
def pon(B,y,t,v=1.,f=.008,g=.03):
    k=min(int(f*sr),len(y)//2); q=min(int(g*sr),len(y)//2); y=y.copy(); y[:k]*=np.linspace(0,1,k)[:,None]; y[-q:]*=np.linspace(1,0,q)[:,None]; i=int(t*sr); n=min(len(y),len(B)-i); B[i:i+n]+=y[:n]*v
# música: ladrones de puntitas (pizzicato, fagot, contrabajo, chasquidos), se corta en seco cuando le apuntan
random.seed(3); TB=480; B=60/132; tk=lambda t:int(round(t/B*TB)); EV=[]; P={0:45,1:32,2:70,3:9,4:46}
n=lambda c,m,t,d,v:(EV.append((t,1,c,m,int(v))),EV.append((t+d,0,c,m,0)))
baj=[45,52,48,52,44,52,47,52,43,50,47,50,42,50,45,50]; T1=16.15; i=0
while i*B<T1:
    t=i*B; m=baj[i%16]; n(1,m-12,t,.3,92); n(0,m,t,.2,86)
    if i%2: n(0,m+12,t+B/2,.15,56); n(0,m+15 if m%12 in(9,4,11) else m+16,t+B/2,.15,56)
    n(9,37 if i%2 else 42,t,.1,50 if i%2 else 34); n(9,42,t+B/2,.1,24); i+=1
mel=[(0,69),(.5,72),(1,71),(1.5,68),(2,69),(3,64),(4,68),(4.5,71),(5,69),(5.5,68),(6,64)]
for v in range(5):
    for a,m in mel:
        t=(v*8+a)*B
        if t<T1-.2: n(2,m-12,t,.2,64); n(0,m+(12 if v%2 else 0),t,.18,60)
mid=mido.MidiFile(ticks_per_beat=TB); tr=mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo",tempo=int(B*1e6)))
for c,p in P.items(): tr.append(mido.Message("program_change",channel=c,program=p))
u=0
for t,s,c,m,v in sorted(EV): k=tk(t+random.uniform(0,.006)*s); tr.append(mido.Message("note_on" if s else "note_off",channel=c,note=m,velocity=v,time=max(0,k-u))); u=max(u,k)
mid.save("m.mid"); SFn=[f for f in glob.glob("/usr/share/sounds/sf2/*.sf2")+glob.glob("/usr/share/soundfonts/*")][0]
subprocess.run(["fluidsynth","-ni","-q","-g","0.6","-r",str(sr),"-F","musica.wav",SFn,"m.mid"],check=True)
V=np.zeros((N+sr,2)); X=np.zeros_like(V); M=np.zeros_like(V); G=np.zeros_like(V)
FX="atempo=1.06,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2"
VOZ=[("n0",0,1.99,0),("n0",2.54,3.68,1.95),("n0",4.32,5.7,3.13),("n0",6.64,7.32,4.6),("n0",7.78,9.06,5.2),("n0",9.4,10.74,6.33),("w0",3.88,5.24,8.36),("n0",12.82,13.74,9.6),("n0",13.92,14.82,10.45),("n0",15.3,16.22,12.0),("n2",17.34,17.86,12.92),("n0",17.68,19.54,13.45),("n0",20.05,20.86,15.38)]
for f,a,b,t in VOZ: pon(V,lee(f"voz/{f}.wav",a,b-a,FX),t)
V*=.16/np.sqrt((V[np.abs(V[:,0])>.01]**2).mean())
EQ="highpass=f=120,acompressor=threshold=-24dB:ratio=3:attack=5:release=100:makeup=2"
def voz(a,l,t,r):
    y=lee("m.mp4" if r[0]=="m" else "y.mp4",a,l,EQ); y*=r[1]/np.sqrt((y**2).mean()); pon(G,y,t,1,.02,.05)
voz(11.55,.88,7.55,("m",.155)); voz(30.32,1.28,16.37,("y",.14))
k=lee("m.mp4",90.12,.75); pon(G,k/np.abs(k).max(),10.57,.55,.01,.3)
s=lambda x,t,v,l=None: pon(X,lee(SFX+x+".mp3",0,l),t,v,.003,.15)
s("pop",1.98,.35); s("whoosh",4.42,.22); s("camera",8.88,.6); s("impact",10.72,.4,1.0); s("pop",10.97,.35); s("whoosh",11.85,.22); s("pop",15.44,.35); s("scratch",16.1,.35,.5)
m=lee("musica.wav")[:N]; q=np.arange(len(m))/sr; m*=np.interp(q,[0,16.1,16.16,17.65],[1,1,0,0])[:,None]; M[:len(m)]=m; M*=.055/np.sqrt((M[:int(15*sr)]**2).mean())
e=np.convolve(np.abs(V[::48,0])+np.abs(G[::48,0]),np.ones(150)/150,"same"); e=np.interp(np.arange(len(V)),np.arange(len(e))*48,e); M*=(1-.45*np.clip(e/.05,0,1))[:,None]
Z=(V+G+X+M)[:N]; Z*=.89/max(.89,np.abs(Z).max()); Z[-int(.02*sr):]*=np.linspace(1,0,int(.02*sr))[:,None]
sf.write("mezcla.wav",Z,sr); sf.write("solovoz.wav",(V+G)[:N].mean(1),sr); print("ok",np.abs(Z).max())
