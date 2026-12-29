import numpy as np,subprocess,re
SR=48000; x=np.frombuffer(subprocess.run(f"ffmpeg -v error -i /home/claude/zona-gta/motor/musica_lib/hype.mp3 -ac 2 -ar {SR} -f f32le -".split(),capture_output=True).stdout,np.float32).reshape(-1,2)
h=480; mo=x.mean(1); fr=np.lib.stride_tricks.sliding_window_view(np.pad(mo,(0,2048)),2048)[::h]*np.hanning(2048); F=np.log1p(np.abs(np.fft.rfft(fr))[:,:300]*20).astype(np.float32); F/=np.linalg.norm(F,axis=1,keepdims=True)+1e-6
best=[]
for d in range(720,845):
    c=(F[:-d]*F[d:]).sum(1); k=np.convolve(c,np.ones(100)/100,"valid"); 
    for i in np.argsort(-k)[:3]:
        if 200<i and i+d<4300: best.append((k[i],d,i+50))
best.sort(reverse=True); print(best[:4]); _,d,i=best[0]
# el bucle empieza en el golpe más fuerte cercano
on=np.maximum(np.diff(np.abs(fr).sum(1)),0); i=i-30+int(np.argmax(on[i-30:i+31])); D=d*h/SR; a=max(i*h-600,0); n=d*h; f=1440
y=x[a:a+n].copy(); w=np.linspace(0,1,f)[:,None]; y[-f:]=y[-f:]*np.cos(w*np.pi/2)+x[a-f:a]*np.sin(w*np.pi/2)
# roce de papel segun la velocidad de la lupa
open("dur.txt","w").write(f"{round(D*60)/60:.6f}"); D=round(D*60)/60; n=round(D*SR); y=y[:n] if len(y)>=n else np.vstack([y,y[-(n-len(y)):]])
import video as V
t=np.arange(n)/SR; tt=np.linspace(0,D,800,endpoint=False); vx,vy=V.fx(tt),V.fy(tt); v=np.hypot(np.gradient(vx,tt),np.gradient(vy,tt)); v=np.interp(t,tt,np.clip(v/2600,0,1))**1.3
r=np.random.default_rng(5).normal(0,1,n); R=np.fft.rfft(r); fq=np.fft.rfftfreq(n,1/SR); R*=np.exp(-((np.log2(np.maximum(fq,1)/3200))/1.1)**2); r=np.fft.irfft(R,n); r/=np.abs(r).max(); s=(r*v*.32)[:,None]
y=y/np.abs(y).max()*.85+s; y.astype(np.float32).tofile("m.raw")
subprocess.run(f"ffmpeg -v error -y -f f32le -ar {SR} -ac 2 -i m.raw -af volume=3.5dB,alimiter=limit=0.86:attack=2:release=60:level=false final.wav",shell=True)
print(D); print(re.findall(r"I: +(-[\d.]+) LUFS|Peak: +(-?[\d.]+)",subprocess.run("ffmpeg -hide_banner -i final.wav -af ebur128=peak=true -f null -",shell=True,capture_output=True,text=True).stderr)[-2:])
