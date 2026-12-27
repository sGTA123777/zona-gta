# 98a: voz + musica propia por escena + efectos (sinteticos y del repo)
import json,mido,subprocess,numpy as np,soundfile as sf,glob,sys,io,contextlib
sys.argv=["x","nada"]; from video import TOM,FIN,TP,MA,tw
sr=48000; N=int(FIN*sr); SFX="/home/claude/zona-gta/motor/sfx/"; r=np.random.default_rng(5)
A={}; 
for i,(a,f) in enumerate(TOM): A.setdefault(f.__name__,[]).append(a)
t0=lambda n,i=0:A[n][i]
def lee(f,l=None,fx="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error"]+(["-t",str(l)] if l else [])+["-i",f,"-af",fx,"-f","f32le","-ac","2","-ar",str(sr),"-"],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
X=np.zeros((N+sr*4,2))
def pon(y,t,v=1.,p=0.):
    if y.ndim==1: y=np.stack([y*(1-max(0,p)*.6),y*(1+min(0,p)*.6)],1)
    y=y.copy(); k=min(140,len(y)); q=min(900,len(y)); y[:k]*=np.linspace(0,1,k)[:,None]; y[-q:]*=np.linspace(1,0,q)[:,None]; i=int(max(0,t)*sr); n=min(len(y),len(X)-i); X[i:i+n]+=y[:n]*v
C_={}
def s(n,t,v,l=None,fx="anull"):
    k=(n,l,fx); 
    if k not in C_: y=lee(SFX+n+".mp3",l,fx); C_[k]=y/np.abs(y).max()
    pon(C_[k],t,v)
T=lambda d:np.arange(int(d*sr))/sr
def ruido(d,lo,hi):
    n=int(d*sr); F=np.fft.rfft(r.normal(0,1,n)); f=np.fft.rfftfreq(n,1/sr); F*=(1/(1+(f/hi)**4))*(1-1/(1+(f/max(lo,1))**4)); y=np.fft.irfft(F,n); return y/np.abs(y).max()
def tono(f,d,arm=(1,),dec=6): 
    t=T(d); ph=2*np.pi*np.cumsum(np.broadcast_to(f(t) if callable(f) else f,t.shape))/sr; return sum(a*np.sin(ph*(i+1)) for i,a in enumerate(arm))*np.exp(-t*dec)
def sirena(d,v0=700,v1=1350,vel=3.2): t=T(d); return tono(lambda t:v0+(v1-v0)*(.5+.5*np.sin(2*np.pi*vel*t)),d,(1,.4,.25,.1),0)
def paso(): y=ruido(.07,150,2500)*np.exp(-T(.07)*60); return y+.7*tono(lambda t:170-900*t,.07,(1,),50)
def boing(f0=180,d=.45): return tono(lambda t:f0*(1+.9*t+.25*np.sin(2*np.pi*16*t)),d,(1,.35,.15),6)
def zas(d=.3,a=500,b=5000): y=ruido(d,a,b); t=T(d)/d; return y*np.sin(np.pi*t**.7)**2
def brill(t,v=.12): [pon(tono(f,.7,(1,.3,.1),6),t+i*.045,v,(i%3-1)*.5) for i,f in enumerate((2093,2637,3136,3951,4699))]
def golpe(t,v=.7): pon(tono(lambda t:95*np.exp(-t*3)+36,1.3,(1,.3),3.2),t,v); pon(ruido(.5,40,900)*np.exp(-T(.5)*12),t,v*.6)
# --- cuarto y TV
s("impact",0,.4,.7); golpe(0,.3); x=t0("t_ojo"); golpe(x,.45); pon(ruido(.2,300,5000)*np.exp(-T(.2)*16),x,.2); a=t0("t_mete"); pon(zas(.4),a+.02,.3); pon(boing(260,.4),a+.02,.2); pon(tono(lambda t:300+1500*t,.7,(1,.5,.2),2.5),a+.36,.13); brill(a+.4,.07); pon(boing(140,.35),a+1.0,.3); s("impact",a+1.0,.32,.6)
# --- coche
a=t0("t_maneja"); mot=lambda d,f:tono(lambda t:f+4*np.sin(20*t),d,(1,.7,.5,.4,.2,.15),0); pon(mot(t0("t_retro")-a,62),a,.05); pon(tono(lambda t:440+0*t,.16,(1,.6,.4),1)+tono(lambda t:554+0*t,.16,(1,.6,.4),1),a+.5,.05)
b=t0("t_retro"); s("scratch",b+(t0("t_bata")-b)*.40,.22); e=t0("t_quita"); x=b+.5; i=0
while x<e: g=min(1,.15+(x-b)/2.2); pon(paso(),x,.34*g,.5*(-1)**i); i+=1; x+=.094 if x>t0("t_bata") else .12
for n in("t_bata","t_corre","t_180","t_pisa"): pon(zas(.28),t0(n)-.08,.26)
pon(mot(t0("t_quita")-t0("t_180"),112),t0("t_180"),.08); pon(tono(lambda t:900+0*t,.09,(1,.5),4),t0("t_180")+.55,.10); pon(tono(lambda t:900+0*t,.09,(1,.5),4),t0("t_180")+.68,.10)
pon(tono(lambda t:1150-300*t+90*np.sin(60*t),.5,(1,.6,.5,.3),2)*.5+.5*ruido(.5,900,4200)*np.exp(-T(.5)*3),t0("t_pisa"),.12)
q=t0("t_quita"); qd=t0("t_adios")-q; pon(ruido(.25,1500,7000)*np.exp(-T(.25)*14),q+.12,.12); brill(q+.5,.09); golpe(q+qd*.62,.4); brill(q+qd*.62+.02,.12)
a=t0("t_adios"); pon(zas(.46,300,3500),a,.55); s("boom",a+.42,.75,1.6); golpe(a+.44,.7); pon(ruido(1.1,60,2400)*np.exp(-T(1.1)*3.4),a+.44,.42); pon(tono(lambda t:900-520*t,.9,(1,.2),1.2),a+.55,.09)
# --- callejon y telefono
a=t0("t_callejon"); pon(ruido(.12,300,2600)*np.exp(-T(.12)*30),a+.1,.3); pon(boing(110,.25),a+.1,.14)
a=t0("t_tel"); pon(zas(.2),a-.04,.22); [pon(tono(f,.09,(1,),2)+tono(g,.09,(1,),2),a+.12+i*.12,.09) for i,(f,g) in enumerate(((697,1477),(697,1209),(697,1209)))]; [pon(tono(lambda t:440+0*t,.2,(1,),.5)+tono(lambda t:480+0*t,.2,(1,),.5),a+.62+i*.3,.06) for i in range(2)]
a=t0("t_5est"); [ (s("ding",a+i*.13,.22,.5),pon(tono(520*2**(i*2/12),.3,(1,.4,.2),9),a+i*.13,.14)) for i in range(5)]
a=t0("t_20pat"); b=t0("t_comieron"); d=b-a; pon(sirena(d,650,1250,2.6)*np.linspace(.5,1,int(d*sr)),a,.075,-.6); pon(sirena(d,560,1080,3.7),a,.06,.6); pon(ruido(.6,200,2600)*np.exp(-T(.6)*5),a,.25)
a=t0("t_heli"); d=b-a; t=T(d); pon(ruido(d,40,700)*(.25+.75*np.maximum(0,np.sin(2*np.pi*13*t))**2),a,.24); pon(zas(.4,200,2000),a,.2)
pon(ruido(.3,400,3000)*np.exp(-T(.3)*10),t0("t_vio"),.1)
a=t0("t_comieron"); s("scratch",a-.10,.2); brill(a+.1,.09)
a=t0("t_nadie"); t=T(1.0); pon(tono(lambda t:70+22*np.sin(9*t)+10*np.sin(23*t),1.0,(1,.8,.6,.4),1.2)*(.6+.4*np.sin(40*t)),a+.45,.24)   # panza
a=t0("t_mole"); [pon(ruido(.05,900,5000)*np.exp(-T(.05)*60),a+.1+i*.19,.13,(-1)**i*.6) for i in range(8)]; s("tada",a,.16,1.2)
a=t0("t_yo5"); s("scratch",a-.04,.22); [ (s("ding",a+.05+i*.09,.2,.4)) for i in range(5)]; golpe(a+.05,.3); pon(sirena(t0("t_jet1")-a,650,1250,3),a,.075)
a=t0("t_jet1"); d=t0("t_cuenta")-a; t=T(d); y=ruido(d,60,2600)*np.interp(t,[0,.5,1.05,1.3,d],[.4,1,1,.35,.18]); pon(y,a,.42); pon(tono(lambda t:300+500*np.minimum(t,1.2),d,(1,.3),.6),a,.05)
a=t0("t_sombra"); golpe(a,.6); a=t0("t_cuenta"); d=MA[1][0]-a; t=T(d); pon(ruido(d,40,900)*np.interp(t,[0,d*.5,d],[.8,.4,0]),a,.1); pon(tono(lambda t:52+0*t,d,(1,.6,.3),0)*np.interp(t,[0,.8,d],[0,.4,1]),a,.12); [ (pon(tono(lambda t:64-40*t,.16,(1,.2),14),x,.5),pon(tono(lambda t:56-40*t,.16,(1,.2),14),x+.17,.35)) for x in np.arange(a+1.0,a+d-.3,.62)]; pon(tono(lambda t:1500-900*t,.4,(1,.2),4),a+.75,.05)
for i,(k,v) in enumerate(((1,.6),(2,.68),(3,.8))): golpe(MA[k][0]-.05,v); s("impact",MA[k][0]-.05,.35,.9)
a=t0("t_congela"); pon(ruido(.6,3500,12000)*np.exp(-T(.6)*6),a+.13,.28); [pon(tono(f,.5,(1,.4),9),a+.13+i*.03,.07) for i,f in enumerate((3100,3700,4400,5200))]
a=t0("t_coco"); [pon(tono(lambda t:900+500*np.sin(30*t),.12,(1,.4),6),a+.1+i*.13,.06) for i in range(4)]; pon(ruido(.12,200,3000)*np.exp(-T(.12)*40),a+.7,.3); pon(boing(210,.3),a+.72,.2); [pon(paso(),a+.95+i*.17,.16) for i in range(5)]
pon(ruido(1.0,30,300)*np.exp(-T(1.0)*2),MA[3][0]-.05,.5); pon(ruido(.35,500,7000)*np.exp(-T(.35)*9),MA[3][0]-.05,.2)
a=t0("t_aterriza"); pon(ruido(.5,100,2200)*np.exp(-T(.5)*6),a,.3); pon(ruido(.35,900,5000)*np.exp(-T(.35)*8),a+.3,.12); [pon(paso(),a+.5+i*.35,.15) for i in range(6)]
a=t0("t_peina"); d=t0("t_apaga")-a; pon(tono(lambda t:500+1500*t,.16,(1,.4),6),a+.3,.13); pon(ruido(.1,700,6000)*np.exp(-T(.1)*40),a+.42,.16); [pon(ruido(.13,1200,6000)*np.sin(np.pi*T(.13)/.13),a+d*.47+i*.285,.14) for i in range(4)]; s("laugh",a+d*.45,.14,1.3)
a=t0("t_apaga"); pon(ruido(.05,500,4000)*np.exp(-T(.05)*90),a+.51,.7); pon(tono(lambda t:900*np.exp(-t*5)+60,.8,(1,.5,.3),3.5),a+.54,.24)
for x in TP: s("pop",x,.3); pon(ruido(.09,700,5000)*np.exp(-T(.09)*40),x+.25,.3); pon(tono(lambda t:150-200*t,.2,(1,.6,.5),10),x+.25,.24)
a=t0("t_pasillo"); d=t0("t_final")-a; t=T(d); pon(np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*17*t)>.2)*(np.sin(2*np.pi*1.4*t)>.1),a,.012); [pon(paso(),a+.2+i*.39,.12) for i in range(4)]
b=t0("t_sala"); d=FIN-b; pon(sirena(d,650,1250,2.6)*np.interp(T(d),[0,t0("t_final")-b,t0("t_final")-b+.1,d],[.5,.5,1,1]),b,.028); [pon(ruido(.025,1500,8000)*np.exp(-T(.025)*120),b+i*.115,.05+.05*(i*.115>t0("t_final")-b)) for i in range(int(d/.115))]
a=t0("t_final"); pon(zas(.25),a-.05,.3); golpe(a,.45)
# --- musica
EV=[]
def n(c,m,t,d,v): t<FIN and EV.extend([(t,1,c,m,int(v)),(min(t+d,FIN+.3),0,c,m,0)])
PR={0:45,1:32,2:24,3:56,4:48,5:10,6:30,7:58,8:0,10:40,11:73}
def persec(a,b,k=0,v=1.):      # galopa en re menor, original
    B=60/168; L=[38,45,38,45,41,48,41,48,43,50,43,50,45,52,45,40]; M=[74,77,81,77,82,81,77,74,72,76,79,76,81,79,76,72]; i=0
    while a+i*B/2<b-.02:
        t=a+i*B/2; n(1,L[(i//2)%16]+k,t,.14,100*v) if i%2==0 else n(2,L[(i//2)%16]+24+k,t,.08,74*v); n(9,42,t,.04,46*v); i%2==0 and n(9,36 if i%4==0 else 38,t,.05,(96 if i%4==0 else 88)*v); n(3,M[i%16]+k,t,.13,(84 if i%4==0 else 66)*v); i+=1
def pizz(a,b,Bp=.30,v=1.,q=(50,57,53,57,49,57,52,55)):
    i=0
    while a+i*Bp<b-.05: n(0,q[i%8],a+i*Bp,.12,84*v); i%2==1 and n(0,q[i%8]+12,a+i*Bp+Bp/2,.1,52*v); i%4==0 and n(1,q[i%8]-12,a+i*Bp,.2,70*v); i+=1
pizz(0,t0("t_mete")-.02,.26,1.05)
a=t0("t_mete"); [n(4,m,a,.9,70) for m in(50,56,59,62)]; [n(5,62+i*3,a+.36+i*.07,.2,70) for i in range(8)]; [n(3,m,a+1.0,.9,92) for m in(50,57,62,65)]; n(9,49,a+1.0,.5,90)
a,b=t0("t_maneja"),t0("t_retro")+(t0("t_bata")-t0("t_retro"))*.40; B=.27
for i in range(int((b-a)/B)): t=a+i*B; n(9,36,t,.05,80) if i%4 in(0,2) else 0; n(9,37,t+B/2*(i%4==1),.05,70); n(1,(43,43,47,50,48,48,52,50)[i%8],t,.2,90); n(2,(71,74,79,74,76,79,84,79)[i%8],t,.22,84); n(11,(79,83,86,83,84,88,91,88)[i%8],t,.2,58)
persec(t0("t_bata")-.02,t0("t_quita")-.03); a=t0("t_quita"); [n(4,m,a,1.0,76+i*6) for i,m in enumerate((50,51,57,62,63))]; [n(9,47,a+i*.05,.04,30+i*3.4) for i in range(int((t0("t_adios")-a)/.05))]
pizz(t0("t_callejon")+.1,t0("t_5est")-.05,.33,.95)
a,b=t0("t_5est"),t0("t_comieron")-.1; persec(a+.65,b,-2,.8); [n(7,m,a+i*.13,.13,88) for i,m in enumerate((50,52,53,55,57))]
a,b=t0("t_comieron"),t0("t_nadie"); [ (n(5,m,a+i*.21,.5,72),n(4,k,a+(i//4)*.84,.8,44) if i%4==0 else 0) for i,(m,k) in enumerate(zip((79,83,86,91,88,84,81,84,86,83,79,83,79),(55,0,0,0,60,0,0,0,62,0,0,0,55)))]
a=t0("t_nadie"); [n(10,m,a+t,d,82) for m,t,d in((74,.05,.5),(73,.5,.3),(70,.8,.35),(69,1.12,.5))]; [n(4,m,a,1.6,46) for m in(50,53,57)]
a,b=t0("t_mole"),t0("t_yo5")-.05; B=.21
for i in range(int((b-a)/B)): t=a+i*B; n(1,(43,50,50,43,50,50,48,50)[i%8],t,.15,88) if i%3==0 else [n(2,m,t,.1,70) for m in(62,67,71)]; m=(79,83,86,88,86,83,81,79)[i%8]; n(3,m,t,.18,88); n(3,m-4 if i%2 else m-3,t,.18,70); n(9,39,t,.04,40)
a=t0("t_yo5"); [n(7,m,a+.05,.5,96) for m in(38,44)]; [n(9,47,a+.5+i*.07,.05,50+i*3) for i in range(int((t0("t_jet1")-a-.5)/.07))]
a,b=t0("t_jet1"),t0("t_cuenta"); B=.195
for i in range(int((b-a)/B)): t=a+i*B; n(6,(40,40,52,40,43,43,55,43,45,45,57,45,47,47,50,47)[i%16],t,.17,92); n(1,(40,40,40,40,43,43,43,43,45,45,45,45,47,47,47,47)[i%16],t,.17,90); n(9,36 if i%4==0 else 38 if i%4==2 else 42,t,.05,92 if i%2==0 else 50); i%4==0 and n(3,(76,79,81,83)[(i//4)%4],t,B*3.6,80)
a=t0("t_congela"); [n(5,m,a+.13+i*.06,.6,60) for i,m in enumerate((98,94,91,87,84))]
a,b=t0("t_aterriza")+.35,t0("t_apaga")-.05; q=(53,52,51,50); [n(7,m,a+i*.42,.4,88) for i,m in enumerate(q)]; pizz(a+1.75,b,.34,.85)
a=t0("t_perdi"); [ (n(8,m,a+t,1.1,64),n(8,m-12,a+t,1.1,46)) for m,t in((69,0),(65,.45),(62,.9),(64,1.3),(60,1.75),(57,2.2))]
a,b=t0("t_pasillo"),t0("t_mama"); [n(5,(74,81,77,82,73,81,76,79)[i%8],a+.05+i*.27,.5,50) for i in range(int((b-a)/.27))]; [n(4,m,t0("t_mama")-.1,.5,60) for m in(62,63,69)]
persec(t0("t_final"),FIN,0,1.0)
TB=480; mid=mido.MidiFile(ticks_per_beat=TB); tr=mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo",tempo=500000))
for c,p in PR.items(): tr.append(mido.Message("program_change",channel=c,program=p))
u=0
for t,o,c,m,v in sorted(EV): x=int(round(t*2*TB)); tr.append(mido.Message("note_on" if o else "note_off",channel=c,note=m,velocity=max(0,min(127,v)),time=max(0,x-u))); u=max(u,x)
mid.save("m.mid"); subprocess.run(["fluidsynth","-ni","-q","-g","0.5","-r",str(sr),"-F","mus.wav",glob.glob("/usr/share/sounds/sf2/Fluid*.sf2")[0],"m.mid"],check=True)
M=lee("mus.wav"); Z0=np.zeros((N,2)); k=min(N,len(M)); Z0[:k]=M[:k]; M=Z0; tt=np.arange(N)/sr
g=np.ones(N)
for a,b in((t0("t_adios")+.40,t0("t_callejon")+.02),(t0("t_cuenta"),t0("t_congela")),(MA[2][0]-.06,MA[2][1]+.05),(MA[3][0]-.06,MA[3][1]+.25),(t0("t_apaga")+.5,t0("t_perdi")-.02),(t0("t_comieron")-.1,t0("t_comieron")-.01),(t0("t_retro")+(t0("t_bata")-t0("t_retro"))*.40,t0("t_bata")-.03)): g[(tt>a)&(tt<b)]=0
g=np.convolve(g,np.ones(1200)/1200,"same"); M*=g[:,None]; M*=.075/np.sqrt((M[np.abs(M[:,0])>.003]**2).mean())
vn,vm=sf.read("voz_n.wav")[0],sf.read("voz_m.wav")[0]; V=np.zeros(N); 
for q in(vn,vm): k=min(N,len(q)); V[:k]+=q[:k]
sf.write("vv.wav",V,sr); V=lee("vv.wav",None,"equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3600:t=q:w=1.2:g=3,acompressor=threshold=-21dB:ratio=3:attack=6:release=110:makeup=2")[:N]
# eco de la cuenta
W=np.zeros((N+sr*2,2)); 
for k in(1,2,3): a,b=int((MA[k][0]-.03)*sr),int((MA[k][1]+.05)*sr); [W.__setitem__(slice(a+int(d*sr),b+int(d*sr)),W[a+int(d*sr):b+int(d*sr)]+V[a:b]*q) for d,q in((.13,.32),(.27,.20),(.42,.12))]
V=V+W[:N]; V*=.15/np.sqrt((V[np.abs(V[:,0])>.02]**2).mean())
e=np.convolve(np.abs(V[::48,0]),np.ones(160)/160,"same"); e=np.interp(np.arange(N),np.arange(len(e))*48,e); d=1-np.clip(e/.05,0,1)
Z=V+X[:N]*(.62+.38*d)[:,None]*.85+M*(.50+.5*d)[:,None]
Z[-int(.03*sr):]*=np.linspace(1,0,int(.03*sr))[:,None]; sf.write("m0.wav",Z*.6,sr,subtype="FLOAT")
j=subprocess.run("ffmpeg -hide_banner -i m0.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -",shell=True,capture_output=True,text=True).stderr; I=float(j.split('"input_i" : "')[1].split('"')[0]); 
for _ in range(3):
    subprocess.run(["ffmpeg","-v","error","-y","-i","m0.wav","-af",f"volume={-14-I}dB,alimiter=limit=0.82:attack=3:release=60:level=0,aresample=48000","final.wav"],check=True)
    j=subprocess.run("ffmpeg -hide_banner -i final.wav -af loudnorm=print_format=json -f null -",shell=True,capture_output=True,text=True).stderr; q=float(j.split('"input_i" : "')[1].split('"')[0]); 
    if abs(q+14)<.4: break
    I+=q+14
print("lufs",q,"tp",j.split('"input_tp" : "')[1].split('"')[0]); 
rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for (a,f),(b,_) in zip(TOM,TOM[1:]+[(FIN,None)]): i,j=int(a*sr),int(b*sr); print(f.__name__,round(rm(V[i:j])),round(rm(X[i:j]*.85)),round(rm(M[i:j])),end=" | ")
