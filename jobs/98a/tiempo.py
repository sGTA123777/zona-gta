# Linea de tiempo: une la toma del chavo con las lineas de la mama; guarda voz.wav y palabras.json
import numpy as np, soundfile as sf, subprocess, json, sys
sys.path.insert(0,"/home/claude/zona-gta/motor"); from asr import transcribe
sr=48000; MA=sys.argv[1] if len(sys.argv)>1 else "3"; VEL=1.07
def lee(f,v): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-af",f"highpass=f=80,atempo={v}","-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
def pal(f):
    t,k,s=transcribe(f); w=[]
    for a,b in zip(k,s):
        if a.startswith(" ") or not w: w.append([b,a.strip()])
        else: w[-1][1]+=a
    return w
def env(x): e=np.sqrt(np.convolve(x**2,np.ones(960)/960,"same")); return e
def tramos(x,um=.012,mn=.16):       # pedazos con voz
    e=env(x)>um*max(1,np.abs(x).max()/.5); i=np.flatnonzero(np.diff(np.r_[0,e.astype(int),0])); r=[[a,b] for a,b in zip(i[::2],i[1::2])]; o=[]
    for a,b in r:
        if o and a-o[-1][1]<mn*sr: o[-1][1]=b
        elif b-a>.05*sr: o.append([a,b])
        elif o: o[-1][1]=b if a-o[-1][1]<.3*sr else o[-1][1]
    return o
N=lee("voz/l5.wav",VEL); M=lee(f"voz/l{MA}.wav",1.); wn=pal("voz/s5.wav"); wm=pal(f"voz/s{MA}.wav")
N*=.11/np.sqrt((N[env(N)>.012]**2).mean()); M*=.115/np.sqrt((M[env(M)>.012]**2).mean())
tn=tramos(N); tm=[]; e=env(M)
i=np.flatnonzero(e[:int(3*sr)]>.01); h=int(1.0*sr)+int(e[int(1.0*sr):int(1.35*sr)].argmin()); q=np.flatnonzero(e[:h]>.01)[-1]; p=h+np.flatnonzero(e[h:]>.01)[0]; print("pausa",q/sr,p/sr); quita=max(0,p-q-int(.42*sr)); M=np.r_[M[:q+int(.2*sr)],M[q+int(.2*sr)+quita:]]; e=env(M); z=quita/sr
for A,B in((0,3.1-z),(3.3-z,5.2-z),(5.2-z,6.95-z),(6.95-z,8.8-z),(8.8-z,len(M)/sr)): v=np.flatnonzero(e[int(A*sr):int(B*sr)]>.007); tm.append((int(A*sr)+v[0],int(A*sr)+v[-1]))
v=np.flatnonzero(e[:tm[0][1]]>.022); print("fin comieron",v[-1]/sr,tm[0]); tm[0]=(tm[0][0],int(v[-1]+.06*sr)); print("mama",[(round(a/sr,2),round(b/sr,2)) for a,b in tm])
esp={}      # despues de esta palabra (indice) va la mama
for i,(b,x) in enumerate(wn):
    if x.startswith("dijo"): esp[i]=(0,.12,.40)
    if x.startswith("mundo"): esp[i]=(1,.30,.14)
    if x.startswith("entera"): esp[i]=(2,.10,.14)
    if x.startswith("turista"): esp[i]=(3,.10,.42)
def corte(i): return wn[i+1][0]/VEL
ORD=[]; T=0.; out=np.zeros(int(90*sr),np.float32); O=out.copy(); W=[]; mapa=[]
def mete(D,x,a,b,t):
    a=max(0,int(a-.03*sr)); b=min(len(x),int(b+.06*sr)); y=x[a:b].copy(); k=int(.012*sr); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); i=int(t*sr); D[i:i+len(y)]+=y; return a/sr
lim=sorted((corte(i),v) for i,v in esp.items()); T=.04
for j,(a,b) in enumerate(tn):
    s=mete(out,N,a,b,T-.03 if T>.03 else 0); mapa.append((a/sr,b/sr,T-a/sr)); fin=T+(b-a)/sr
    sig=tn[j+1][0]/sr if j+1<len(tn) else None; g=min(.17,(sig-b/sr)) if sig else 0
    if sig and any(x.startswith('coche') and abs(q_/VEL-a/sr)<(b-a)/sr+.05 and wn[i_+1][0]/VEL>b/sr-.1 for i_,(q_,x) in enumerate(wn[:-1])): g=.62
    ex=[v for q,v in lim if sig and b/sr<=q+.12 and sig>q-.25]
    if ex:
        k,g1,g2=ex[0]; lim=[l for l in lim if l[1]!=ex[0]]; ma,mb=tm[k]; mete(O,M,ma,mb,fin+g1); ORD.append((k,fin+g1,fin+g1+(mb-ma)/sr)); T=fin+g1+(mb-ma)/sr+g2
    else: T=fin+g
k=4; ma,mb=tm[-1]; t0=fin+.55; mete(O,M,ma,mb,t0); ORD.append((4,t0,t0+(mb-ma)/sr)); FIN=t0+(mb-ma)/sr
def m(t):
    t/=VEL; q=[d for a,b,d in mapa if t>=a-.26]; return t+(q[-1] if q else mapa[0][2])
W=[]
for b,x in wn: W.append([round(max(m(b),W[-1][0]+.06 if W else 0),2),x])
sf.write("voz_n.wav",out[:int((FIN+3)*sr)],sr); sf.write("voz_m.wav",O[:int((FIN+3)*sr)],sr)
json.dump(dict(w=W,mama=ORD,fin=FIN),open("t.json","w"),ensure_ascii=False)
print("fin",round(FIN,2),"mama",[(k,round(a,2),round(b,2)) for k,a,b in ORD]); print(" ".join(f"{x}@{b}" for b,x in W))
# segunda medida: se escucha la voz ya montada y se corrige cada palabra; se guarda el tramo del ultimo ¿Mama?
import difflib
subprocess.run("ffmpeg -v error -y -i voz_n.wav -ac 1 -ar 16000 vn16.wav",shell=True); w2=pal("vn16.wav"); lp=lambda x:x.lower().strip("¡!¿?.,:;…")
sm=difflib.SequenceMatcher(None,[lp(x) for _,x in W],[lp(x) for _,x in w2],autojunk=False); dif=[]
for a,b,k in sm.get_matching_blocks():
    for i in range(k):
        d=w2[b+i][0]-W[a+i][0]; dif.append((round(d,2),W[a+i][1]))
        if abs(d)<1: W[a+i][0]=round(w2[b+i][0],2)
print("cambios>.15:",[x for x in dif if abs(x[0])>.15],len(dif),len(W))
for i in range(1,len(W)): W[i][0]=max(W[i][0],round(W[i-1][0]+.05,2))
j_=json.load(open("t.json")); j_["w"]=W; j_["seg"]=[(round(a+d,2),round(b+d,2)) for a,b,d in mapa]; json.dump(j_,open("t.json","w"),ensure_ascii=False); print("ultimos",j_["seg"][-3:]); print(" ".join(f"{x}@{b}" for b,x in W))
