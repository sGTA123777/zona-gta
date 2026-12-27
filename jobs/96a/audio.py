# 96a: el six. Voz short-96w toma 1 (Puck), golpes de vidrio reales del juego, musica propia de asalto
import mido,subprocess,numpy as np,soundfile as sf,glob
sr=48000; D=15.4; N=int(D*sr); SFX="/home/claude/zona-gta/motor/sfx/"; A="Iy6I9G2WoBo.mp4"
def lee(f,a=0,l=None,fx="anull"):
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(a)]+(["-t",str(l)] if l else [])+["-i",f,"-af",fx,"-f","f32le","-ac","2","-ar",str(sr),"-"],capture_output=True).stdout; return np.frombuffer(r,np.float32).reshape(-1,2).copy()
def pon(B,y,t,v=1.,f=.006,g=.03):
    k=min(int(f*sr),len(y)//2); q=min(int(g*sr),len(y)//2); y=y.copy(); y[:k]*=np.linspace(0,1,k)[:,None]; y[-q:]*=np.linspace(1,0,q)[:,None]; i=int(t*sr); n=min(len(y),len(B)-i); B[i:i+n]+=y[:n]*v
V=np.zeros((N+sr,2)); X=np.zeros_like(V); M=np.zeros_like(V); C="highpass=f=85,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,atempo=1.10"
for a,b,t in [(.05,1.32,.05),(1.42,3.36,1.34),(3.62,5.52,3.14),(5.54,7.22,5.32),(7.3,8.2,7.22),(8.2,9.45,8.37),(9.47,10.37,9.82),(10.34,11.97,10.84),(11.96,12.85,13.1),(12.84,14.05,14.04)]:
    y=lee("voz2/1.wav" if t<3 else "voz3/0.wav",a,b-a,C.replace("1.10","1.0" if t>14 else "1.03" if 10.8<t<11 else "1.10")); y*=.16/np.sqrt((y[np.abs(y[:,0])>.012]**2).mean()); pon(V,y,t)
G={"h":lee(A,308.655,.62),"s":lee(A,188.42,.5),"j":lee(A,20.33,.62)}
for g in G: G[g]*=.95/np.abs(G[g]).max()
for g,t,v in [("h",.6,.42),("s",4.8,.5),("j",6.75,.52),("h",8.0,.5),("j",9.4,.52),("h",10.42,.55)]: pon(X,G[g],t,v,.002,.2); pon(X,lee(SFX+"impact.mp3",0,.6),t,.22,.003,.2)
s=lambda x,t,v,l=None: pon(X,lee(SFX+x+".mp3",0,l),t,v,.003,.12)
for i in range(6): s("pop",1.55+i*.15,.24)
for t in (3.1,5.3,7.2,9.8,10.87,11.6): s("whoosh",t-.06,.15)
q=np.arange(int(.32*sr))/sr; r=np.random.default_rng(3); z=r.normal(0,1,len(q)); z=np.diff(z,prepend=0)*np.exp(-q*11)*.09; pon(X,np.repeat(z[:,None],2,1),13.95,1)   # destapa
J=lee('HOlRTu5Jy9o.mp4',634.5,2.42,'highpass=f=40'); J*=.42/np.abs(J).max(); pon(X,J*np.interp(np.arange(len(J))/sr,[0,1.35,1.5,2.42],[1,1,.45,.4])[:,None],11.58,1,.02,.08)
EV=[]; TB=480; B=60/124; TF=13.0
def n(c,m,t,d,v): EV.extend([(t,1,c,m,int(v)),(t+d,0,c,m,0)])
bajo=[38,38,41,38,43,41,38,36]; k=0
while k*B<TF:
    t=k*B; n(1,bajo[k%8],t,.3,92); 
    if k%2: n(9,39,t,.05,58)
    n(9,42,t,.04,34); n(9,42,t+B/2,.04,24)
    if k%2==0: n(9,36,t,.05,70)
    k+=1
me=[(0,62),(.5,65),(1,69),(1.75,68),(2.5,65),(3,62),(4,60),(4.5,63),(5,67),(5.75,65),(6.5,63),(7,60)]
for v in range(4):
    for a,m in me:
        if (v*8+a)*B<TF: n(0,m,(v*8+a)*B,.2,66); n(2,m+12,(v*8+a)*B,.2,30)
for m in (50,57,62,66,69): n(3,m,13.97,1.4,60)      # acorde feliz al destaparla
for m in (38,50,57,62,66): n(4,m,11.6,.75,88); n(4,m,12.4,.5,92)
for e,m in enumerate((74,78,81,86)): n(4,m,11.6+e*B/2,.22,86)
for e in range(6): n(9,45-e//2*2,11.0+e*.1,.08,70+5*e)
n(9,49,11.6,1,92)
mid=mido.MidiFile(ticks_per_beat=TB); tr=mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo",tempo=int(B*1e6)))
for c,p in {0:45,1:32,2:11,3:24,4:61}.items(): tr.append(mido.Message("program_change",channel=c,program=p))
u=0
for t,o,c,m,v in sorted(EV): x=int(round(t/B*TB)); tr.append(mido.Message("note_on" if o else "note_off",channel=c,note=m,velocity=v,time=max(0,x-u))); u=max(u,x)
mid.save("m.mid"); SFn=(glob.glob("/usr/share/sounds/sf2/*.sf2")+glob.glob("/usr/share/soundfonts/*"))[0]
subprocess.run(["fluidsynth","-ni","-q","-g","0.6","-r",str(sr),"-F","musica.wav",SFn,"m.mid"],check=True)
m=lee("musica.wav")[:N]; z=np.arange(len(m))/sr; m*=np.interp(z,[0,12.98,13.05,13.93,13.95,15.4],[1,1,0,0,1,1])[:,None]; M[:len(m)]=m; M*=.06/np.sqrt((M[:int(10*sr)]**2).mean())
e=np.convolve(np.abs(V[::48,0]),np.ones(150)/150,"same"); e=np.interp(np.arange(len(V)),np.arange(len(e))*48,e); M*=(1-.4*np.clip(e/.05,0,1))[:,None]
Z=(V+X+M)[:N]; Z*=1.06; Z=np.where(np.abs(Z)>.6,np.sign(Z)*(.6+.25*np.tanh((np.abs(Z)-.6)/.25)),Z); Z[-int(.02*sr):]*=np.linspace(1,0,int(.02*sr))[:,None]; sf.write("m0.wav",Z,sr); subprocess.run(["ffmpeg","-y","-v","error","-i","m0.wav","-af","aresample=192000,alimiter=limit=0.72:attack=2:release=60:level=0,aresample=48000","mezcla.wav"],check=True); print("ok")
