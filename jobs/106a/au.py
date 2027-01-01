import numpy as np,soundfile as sf,subprocess,ed
from scipy.signal import butter,sosfiltfilt,resample_poly
SR=48000;n=round(ed.TOT*SR);o=np.zeros((n+SR,2))
for i,(v,a,b,*_) in enumerate(ed.S):
    if v=="HOLD":v,a,b=ed.R,541.0,541.0+(b-a);q=.6       # ambiente de calle bajo la foto fija
    else:q=1
    subprocess.run(f"ffmpeg -v error -y -ss {a-.02} -t {b-a+.08} -i {v} -ar {SR} -ac 2 z.wav",shell=True);x,_=sf.read("z.wav")
    r=np.sqrt((x**2).mean())+1e-6;x=x*q*min(2.2,.14/r);k=int(.02*SR);x[:k]*=np.linspace(0,1,k)[:,None];w=int(.06*SR);x[-w:]*=np.linspace(1,0,w)[:,None]
    p=int((ed.T[i]-.02)*SR)
    if p<0:x=x[-p:];p=0
    o[p:p+len(x)]+=x[:len(o)-p]

o=o[:n];d=np.ones(n);g=np.zeros(n);s=butter(2,[220,7000],'bp',fs=SR,output='sos')
for name,t in ed.VO:
    x,r=sf.read(f"vo_{name}.wav");x=resample_poly(x,SR,r);x=sosfiltfilt(s,x);x=x/np.abs(x).max();x=np.tanh(1.8*x)*.62
    p=int(t*SR);x=x[:n-p];g[p:p+len(x)]+=x;d[max(0,p-3000):p+len(x)+2400]=.42
b=int(.05*SR);d=np.convolve(d,np.ones(b)/b,'same')
x=o*d[:,None]+g[:,None];x=np.tanh(x*1.1)/1.05;sf.write("mix.wav",x,SR);print("dur",n/SR)
