import numpy as np,subprocess,video as V
SR=48000;m=V.marks;N=int(V.TOT*SR);S="/home/claude/zona-gta/motor/"
def rd(f,a=0,d=None,af="anull"):
    c=f"ffmpeg -nostdin -v error -ss {a} "+(f"-t {d} " if d else "")+f"-i {f} -af {af} -ar {SR} -ac 2 -f f32le -"
    return np.frombuffer(subprocess.run(c,shell=True,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
o=np.zeros((N,2),np.float32)
def put(x,t,g=1,fi=.006,fo=.02):
    a=int(t*SR);x=x[:max(0,N-a)].copy();n=len(x)
    if n<10:return
    e=np.ones(n);k=min(int(fi*SR),n//2);e[:k]=np.linspace(0,1,k);k=min(int(fo*SR),n//2);e[-k:]*=np.linspace(1,0,k)
    o[a:a+n]+=x*e[:,None]*g
for s,t in zip(V.SEG,m):   # sonido real del juego
    if s[0]=="Z": put(rd("jason_raw.mov",7.4,.75),t,1.2,.03,.3);continue
    f="jason_raw.mov" if s[0]=="J" else "moto_raw.mov"
    put(rd(f,s[1],s[2]-s[1],"anull" if s[3]==1 else f"atempo={s[3]}"),t,(3.4 if s[0]=="J" and s[1]<7 else 1.3 if s[0]=="J" else 2.2))
mus=rd(S+"musica_lib/hype.mp3");r=np.array([np.sqrt((mus[i:i+SR//2]**2).mean()) for i in range(0,len(mus)-SR//2,SR//4)])
i0=int(np.argmax([r[i+1:i+9].mean()-r[max(0,i-8):i+1].mean() if i>7 else -1 for i in range(len(r)-30)]))*SR//4
fin=m[4]+(5.02-2.98)      # el auto toca el piso: se corta la musica
put(mus[i0:i0+int((fin-V.tV)*SR)],V.tV+.05,.42,.05,.03);print("musica desde",i0/SR,"corta en",round(fin,2))
pop,ding,wh,im,bo=[rd(S+"sfx/%s.mp3"%x) for x in("pop","ding","whoosh","impact","boom")]
put(pop,0.03,.7)
for t in(V.tV,V.tC):put(pop,t,.7)
put(im,m[1]+1.0,.55);put(im,m[2]+1.43,.55)
put(wh,m[4]+(4.18-2.98),.9);put(im,fin,.8);put(ding,V.tY,.6)
o*=.9/np.abs(o).max() if np.abs(o).max()>.9 else 1
open("a.raw","wb").write(o.astype(np.float32).tobytes())
subprocess.run(f"ffmpeg -nostdin -v error -y -f f32le -ar {SR} -ac 2 -i a.raw -af loudnorm=I=-14:TP=-1.2:LRA=11 -ar {SR} final.wav",shell=True)
