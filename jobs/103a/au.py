import numpy as np,subprocess,soundfile as sf
from ed import C,A,B
SR=48000
def rd(p,a,d):
    x=subprocess.run(f"ffmpeg -nostdin -v error -ss {a} -t {d} -i {p} -f f32le -ac 2 -ar {SR} -".split(),capture_output=True).stdout
    return np.frombuffer(x,np.float32).reshape(-1,2).copy()
G={i:0 for i in range(17)};G.update({12:-2,13:-2,14:-3,15:3,16:4})
N=[round((c[2]-c[1])*60)*800 for c in C];T=sum(N);o=np.zeros((T+SR,2));P=2400  # 50 ms de cruce
def rms(x): 
    e=np.sqrt((x[:len(x)//2400*2400].reshape(-1,2400,2)**2).mean((1,2)));return np.percentile(e,85)
p=0
for i,c in enumerate(C):
    a=c[7] or c[1];pre=P/SR if i else 0
    x=rd(c[0],a-pre,(N[i]+(P if i else 0)+P)/SR)
    g=0.11/max(rms(x),1e-3) if i not in(12,13,14) else 0.16/rms(x);g=min(g,4)*10**(G[i]/20)
    x*=g;k=np.linspace(0,1,2*P)[:,None]**.5
    st=p-(P if i else 0)
    if i: x[:2*P]*=k[:min(2*P,len(x))]
    x[-2*P:]*=k[::-1] if i<len(C)-1 else 1
    o[st:st+len(x)]+=x;p+=N[i];print(i,round(20*np.log10(g),1),end=" ")
o=o[:T]
# cierre en bucle: la cola se funde con el inicio
f=int(.12*SR);o[-f:]*=np.linspace(1,.25,f)[:,None]
sf.write("mix0.wav",o,SR);print(T/SR)
