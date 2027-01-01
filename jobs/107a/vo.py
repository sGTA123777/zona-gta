# compacta la voz: pausas cortas, respiro antes del final
import sys,numpy as np,soundfile as sf,librosa,subprocess,json
sys.path.insert(0,"/home/claude/zona-gta/motor")
src,out,tempo=sys.argv[1],sys.argv[2],float(sys.argv[3])
y,s=librosa.load(src,sr=48000);iv=librosa.effects.split(y,top_db=36,frame_length=2048,hop_length=256)
P=[];[P.append([a,b]) if not P or a-P[-1][1]>s*.09 else P[-1].__setitem__(1,b) for a,b in iv]
o=[np.zeros(int(.03*s))]
for i,(a,b) in enumerate(P):
    a2=max(0,a-int(.03*s));b2=min(len(y),b+int(.07*s));g=y[a2:b2].copy();n=int(.01*s);g[:n]*=np.linspace(0,1,n);g[-n:]*=np.linspace(1,0,n);o.append(g)
    if i+1<len(P):
        gap=(P[i+1][0]-b)/s;k=min(gap,.10) if gap<.3 else min(.14,gap*.35)
        if i+1==len(P)-1:k=.55
        o.append(np.zeros(int(k*s)))
sf.write("/tmp/vo0.wav",np.concatenate(o),s)
subprocess.run(f"ffmpeg -v error -y -i /tmp/vo0.wav -af rubberband=tempo={tempo}:formant=preserved,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2 -ar 48000 -ac 1 {out}",shell=True,check=True)
subprocess.run(f"ffmpeg -v error -y -i {out} -ar 16000 {out[:-4]}_16.wav",shell=True,check=True)
print(round(len(sf.read(out)[0])/48000,2))
