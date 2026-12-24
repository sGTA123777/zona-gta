# "Jingle Bells" (dominio público, 1857) solo con sonidos de GTA 6: gritos afinados (WORLD), golpes y claxon
import numpy as np,subprocess,pyworld as pw,soundfile as sf,json
SR=48000
def lee(f,t,d,fx="anull"):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-t",str(d),"-i",f"/home/claude/nav/{f}.mp4","-af",fx,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).astype(float)
Q,R="qWzqd0Y-6ik","RjQMruGIfEM"
HZ=dict(C=261.63,D=293.66,E=329.63,F=349.23,G=392.0,C5=523.25)
# cada nota tiene su cantante (grito real del juego, el más cercano en tono)
VOZ=dict(E=(Q,801.84,.42),G=(Q,72.93,.42),F=(Q,801.33,.41),C=(Q,409.04,.38),D=(Q,660.0,.30))
_c={}
def canta(n,d,vib=True):
    k=(n,round(d,3))
    if k in _c: return _c[k]
    f,t,l=VOZ[n]; x=lee(f,t,l,"highpass=f=150"); f0,tt=pw.harvest(x,SR,f0_floor=110,f0_ceil=900); f0=pw.stonemask(x,f0,tt,SR); sp=pw.cheaptrick(x,f0,tt,SR); ap=pw.d4c(x,f0,tt,SR)
    m=int(d/.005)+1; a=max(2,int(len(f0)*.12)); idx=np.concatenate([np.arange(a),np.linspace(a,len(f0)-3,max(1,m-a))])[:m]; i=np.clip(np.round(idx).astype(int),0,len(f0)-1)
    q=np.arange(m)*.005; g=np.full(m,HZ[n]); g*=2**(((-.6*np.exp(-q/.018))+(.22*np.sin(2*np.pi*6*q)*np.clip((q-.12)/.1,0,1) if vib else 0))/12)
    y=pw.synthesize(g,sp[i].copy(order="C"),np.clip(ap[i]*.8,0,1).copy(order="C"),SR)[:int(d*SR)]; y/=np.abs(y).max()+1e-9
    e=np.ones(len(y)); r=int(.045*SR); e[:int(.004*SR)]=np.linspace(0,1,int(.004*SR)); e[-r:]=np.linspace(1,0,r); _c[k]=y*e; return _c[k]
GOL=dict(E=(Q,309.50),G=(Q,492.40),C=(Q,183.36),D=(R,295.30),F=(Q,358.68),E2=(R,475.22))
def golpe(n):
    f,t=GOL[n]; y=lee(f,t-.005,.22,"highpass=f=45"); y=y/(np.abs(y).max()+1e-9); y[-2400:]*=np.linspace(1,0,2400); return y
HX=lee(R,509.3,.9,"highpass=f=180,lowpass=f=5000"); 
def claxon(hz,d):
    r=hz/411.0; q=np.arange(int(d*SR))*r; q=q%(len(HX)-1); y=np.interp(q,np.arange(len(HX)),HX); y/=np.abs(y).max()+1e-9; k=int(.02*SR); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); return y
b1,b2=.285,.225
COM=[[("E",1),("E",1),("E",2)],[("E",1),("E",1),("E",2)],[("E",1),("G",1),("C",1.5),("D",.5)],[("E",4)],[("F",1),("F",1),("F",1.5),("F",.5)],[("F",1),("E",1),("E",1),("E",.5),("E",.5)],[("E",1),("D",1),("D",1),("E",1)],[("D",2),("G",2)]]
COM+=COM[:6]+[[("G",1),("G",1),("F",1),("D",1)]]
ACO=["C","C","C","C","F","C","G","G","C","C","C","C","F","C","G"]; CH=dict(C=(130.81,329.63,392.0),F=(174.61,349.23,440.0),G=(196.0,293.66,392.0))
T=0; N=[]; BAT=[]
for i,c in enumerate(COM):
    b=b1 if i<8 else b2; u=T
    for n,d in c: N.append(dict(t=round(u,4),d=round(d*b,4),n=n,comp=i)); u+=d*b
    for k in range(4): BAT.append((T+k*b,"K" if k%2==0 else "S",i)); 
    T+=4*b
FIN=T; D=FIN+2.88   # caída larga y WASTED
def mezcla():
    L=int((D+.5)*SR); V=np.zeros(L); G=np.zeros(L); H=np.zeros(L); B=np.zeros(L)
    def pon(X,y,t,v):
        i=int(t*SR); y=y[:max(0,L-i)]; X[i:i+len(y)]+=v*y
    for x in N:
        pon(V,canta(x["n"],max(.13,x["d"]*.94)),x["t"],1.); pon(G,golpe(x["n"]),x["t"],.62); pon(H,claxon(HZ[x["n"]],x["d"]*.85),x["t"],.30)
    for t,k,i in BAT:
        bb=b1 if i<8 else b2
        if i>=4 and k=="K":
            y=golpe("C"); y=np.interp(np.arange(0,len(y),.62),np.arange(len(y)),y); pon(B,y,t,.55); pon(H,claxon(CH[ACO[i]][0],bb*.8),t,.26)
        if i>=4 and k=="S":
            pon(B,golpe("G"),t,.34); [pon(H,claxon(h,bb*.45),t,.10) for h in CH[ACO[i]][1:]]
        if i>=8: pon(B,golpe("E2")[:int(.07*SR)],t+bb/2,.22)
    # última nota: el grito de la caída, empieza en do agudo y se va para abajo; agua y WASTED con su sonido real
    x=lee(Q,805.30,1.5,"highpass=f=120"); f0,tt=pw.harvest(x,SR,f0_floor=110,f0_ceil=900); f0=pw.stonemask(x,f0,tt,SR); sp=pw.cheaptrick(x,f0,tt,SR); ap=pw.d4c(x,f0,tt,SR); q=tt/tt[-1]
    g=np.where(q<.22,HZ["C5"],HZ["C5"]*2**(-(np.clip((q-.22)/.78,0,1)**1.3)*14/12)); y=pw.synthesize(g,sp,ap*.8,SR); y/=np.abs(y).max(); pon(V,y[:int(1.5*SR)],FIN,1.); 
    w=lee(Q,809.02,.5); w/=np.abs(w).max(); w[-4800:]*=np.linspace(1,0,4800); pon(G,w,FIN+1.40,1.0)
    w=lee(Q,811.12,1.2); w/=np.abs(w).max(); pon(G,w,FIN+1.82,1.25)
    return V,H,G,B
if __name__=="__main__":
    V,H,G,B=mezcla(); M=V*.62+H*.8+G*.55+B*.7; M=np.tanh(M*1.15); M=M[:int(D*SR)]; k=int(.05*SR); M[-k:]*=np.linspace(1,0,k)
    sf.write("mezcla.wav",np.stack([M,M],1)*.9,SR); sf.write("melodia.wav",(V*.62+H*.5)[:int(D*SR)]*.8,SR); json.dump(dict(N=N,BAT=BAT,FIN=FIN,D=D,b=[b1,b2]),open("notas.json","w")); print("dur",round(D,2),"fin",round(FIN,2),"notas",len(N))
    import librosa
    for nom,z in (("melodia",(V*.62+H*.5)),("mezcla",M)):
        ok=0; mal=[]
        for x in N:
            s=z[int((x["t"]+.03)*SR):int((x["t"]+x["d"]*.85)*SR)]
            f0,t=pw.harvest(s.astype(float).copy(),SR,f0_floor=200,f0_ceil=460); f=np.median(f0[f0>0]) if (f0>0).any() else 0
            if f and abs(12*np.log2(f/HZ[x["n"]]))<.6: ok+=1
            else: mal.append((x["comp"],x["n"],round(float(f))))
        print(nom,ok,"/",len(N),mal[:12])
