import numpy as np,soundfile as sf,json,subprocess
import ed
SR=48000;g,_=sf.read("src.wav");n=round(ed.TOT*SR);o=np.zeros((n+SR,2))
M={"wav":"w.wav"}
G=[1.6,1.0,1.25,1.4,1.6,1.8,1.5,1.7,1.9,1.4,.75,.8,1.6,1.8,1.5,1.4]
for i,((s,t,d,_,_),q) in enumerate(zip(ed.C,G)):
    if i in(0,15): s=469.2 if i==0 else 470.9        # calle: el original trae música desde 474
    s+=ed.AUD.get(i,0)
    a=int((s-.03)*SR);L=int((d+.09)*SR);x=g[a:a+L].copy()*q
    k=int(.03*SR);x[:k]*=np.linspace(0,1,k)[:,None];w=int(.06*SR);x[-w:]*=np.linspace(1,0,w)[:,None]
    p=int((t-.03)*SR);
    if p<0: x=x[-p:];p=0
    o[p:p+len(x)]+=x[:len(o)-p]
o=o[:n]
m,_=sf.read(M["wav"]);m=m if m.ndim==2 else np.stack([m,m],1)
st=76.60            # segundo de la música que cae en t=0
i0=round(st*SR);mm=np.zeros((n,2));a=max(0,-i0);z=m[max(i0,0):max(i0,0)+n-a];mm[a:a+len(z)]=z
f=int(.35*SR);mm[-f:]*=np.linspace(1,.15,f)[:,None]
env=np.abs(o).max(1);b=int(.05*SR);e=np.sqrt(np.convolve(env**2,np.ones(b)/b,'same'));duck=1-.35*np.clip(e/.15,0,1)

# el tema empieza bajito: subo la primera mitad para que se oiga en el celular
bb=int(1.5*SR);r=np.sqrt(np.convolve((mm**2).mean(1),np.ones(bb)/bb,'same')+1e-9);mm*=(.115/r)[:,None]**.65*(r.max()/.115)**0
mm*=.115/np.sqrt((mm**2).mean())
x=mm*duck[:,None]+o*.75;x=np.tanh(x*1.15)/1.05
sf.write("mix0.wav",x,SR)
print("juego",np.sqrt((o**2).mean()),"dur",n/SR)
