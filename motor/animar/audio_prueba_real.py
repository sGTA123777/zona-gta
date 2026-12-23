import numpy as np, subprocess
SR=48000; N=int(5.0*SR)
def c(f,ss=0,d=None):
    o=["ffmpeg","-v","error","-ss",str(ss)]+(["-t",str(d)] if d else [])+["-i",f,"-ar",str(SR),"-ac","2","-f","f32le","-"]; return np.frombuffer(subprocess.run(o,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
rms=lambda x:np.sqrt((x**2).mean())+1e-9
M=np.zeros((N+SR*2,2))
def pon(x,t,db,fi=.005,fo=.05,pico=False):
    x=x/(np.abs(x).max()+1e-9 if pico else rms(x))*10**(db/20); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; i=int(t*SR); x=x[:max(0,len(M)-i)]; M[i:i+len(x)]+=x
S="/home/claude/zb/motor/sfx/"; IMP=2.1+.62*.95
pon(c("so2/ovacion_0.mp3",3,3.0),0,-33,.3,.4)                       # público de fondo
pon(c("so2/gol_1.mp3",.0,3.0),IMP+.02,-21,.12,.9)                   # estalla la grada con el golpe
pon(c("so2/rugido_0.mp3",1,2.6),IMP+.05,-27,.2,.8)
pon(c(S+"heart.mp3",0,1.0),.05,-9,pico=True)
for k,t in enumerate((1.12,1.42,1.72,1.98)): pon(c("so/pasto_2.mp3",[0,.55,1.07,1.58][k],.32),t,-12,pico=True)
r=c(S+"riser.mp3"); pon(r,IMP-len(r)/SR-.03,-13,pico=True)
pon(c("so/patada_1.mp3",.06,.45),IMP-.017,-1,.001,.2,True); pon(c(S+"impact.mp3",0,1.0),IMP-.005,-6,.001,.5,True); pon(c(S+"boom.mp3",0,1.4),IMP,-9,.001,.9,True)
pon(c(S+"whoosh.mp3"),3.05,-9,pico=True); pon(c(S+"swoosh.mp3",0,.6),3.35,-7,pico=True); pon(c(S+"impact.mp3",0,.8),3.85,-10,.001,.5,True)
M=M[:N]; M[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR))[:,None]; M=np.tanh(M*1.1)/1.1
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","loudnorm=I=-15:TP=-1.5:LRA=11","-ar","48000","audio.wav"],input=M.astype(np.float32).tobytes())
