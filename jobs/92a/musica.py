# música original de 92a: pizzicato chistoso, se vuelve heroica cuando la orca queda libre, y se corta en seco cuando regresa (FluidR3 GM, MIT)
import mido,random,subprocess,pathlib
random.seed(7); TB=480; B=.5; tk=lambda t:int(round(t/B*TB)); EV=[]
P={0:45,1:48,2:70,3:9,4:60,5:47,6:52,7:32}   # pizzicato, cuerdas, fagot, glock, corno, timbal, coro, bajo
n=lambda c,m,t,d,v:(EV.append((t,1,c,m,int(v))),EV.append((t+d,0,c,m,0)))
def ac(c,ms,t,d,v): [n(c,m,t,d,v) for m in ms]
def exp(c,a,b,x,y):
    for i in range(25): EV.append((a+(b-a)*i/24,2,c,11,int(x+(y-x)*i/24)))
# 0-12: caminadito travieso en do menor (fagot + pizzicato)
baj=[48,55,51,55, 48,55,51,55, 44,51,48,51, 43,50,47,50]
for i in range(24):
    t=i*.5; m=baj[i%16]; n(7,m-12,t,.3,74); n(0,m,t,.25,80); ac(0,[m+12,m+15 if m%12 in(0,7) else m+16],t+.25,.18,50)
for t,m,d in [(3.25,60,.2),(3.5,63,.2),(3.75,67,.4),(4.25,66,.2),(4.5,67,.5),(6.5,60,.2),(6.75,62,.2),(7,63,.4),(7.5,67,.2),(7.75,65,.2),(8,63,.5)]: n(2,m,t,d,82); n(0,m+12,t,d,58)
for t,m in [(9,84),(9.25,87),(9.5,91),(10.5,84),(10.75,87),(11,91),(11.25,96)]: n(3,m,t,.6,58)   # el collar brilla
exp(1,10.6,12.35,25,110); ac(1,[55,59,62,67],10.6,1.75,84); n(5,43,11.9,.5,60); n(5,43,12.15,.5,84)
# 12.4-16.05: libertad, do mayor en grande
for c in (1,4,6): EV.append((12.36,2,c,11,118))
for t,b,ms,me in [(12.4,48,[55,60,64,67],[(0,.6,67),(.6,.6,72)]),(13.6,53,[57,60,65,69],[(0,.6,77),(.6,.6,76)]),(14.8,55,[59,62,67,71],[(0,.6,79),(.6,.7,83)])]:
    ac(1,ms,t,1.2,94); ac(6,ms[1:],t,1.2,74); n(1,b-12,t,1.2,96); n(5,b-12,t,1,104); n(7,b-12,t,1.1,90)
    for a,d,m in me: n(4,m-12,t+a,d,104); n(1,m,t+a,d,100); n(3,m+12,t+a,.8,60)
    for i in range(8): n(0,ms[i%4]+12,t+i*.15,.14,62)
# 21.4-24.5: vuelve el caminadito, chiquito
for t,m,v in [(21.4,48,60),(21.9,55,52),(22.4,51,56),(22.9,47,52)]: n(0,m,t,.25,v); n(7,m-12,t,.3,v)
n(0,60,24.05,.2,88); n(0,55,24.18,.2,84); n(0,48,24.31,.2,96); n(7,36,24.31,.2,96); n(2,48,24.31,.18,80)
mf=mido.MidiFile(ticks_per_beat=TB); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=int(B*1e6)))
for c,p in P.items(): tr.append(mido.Message('program_change',channel=c,program=p)); tr.append(mido.Message('control_change',channel=c,control=91,value=55))
u=0
for t,k,c,m,v in sorted(EV,key=lambda e:(tk(e[0]),e[1])):
    x=tk(t); tr.append(mido.Message('control_change',channel=c,control=m,value=v,time=x-u) if k==2 else mido.Message('note_on',channel=c,note=m,velocity=min(127,v) if k else 0,time=x-u)); u=x
T=pathlib.Path('/tmp/cine_92a'); mf.save(T/'m.mid')
subprocess.run(f'fluidsynth -ni -g 0.6 -r 48000 -F {T}/m0.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 {T}/m.mid',shell=True,capture_output=True,check=True)
# corte en seco cuando la orca regresa
subprocess.run(f"ffmpeg -v error -y -i {T}/m0.wav -af \"volume=0:enable='between(t,16.06,21.35)'\" {T}/musica.wav",shell=True,check=True)
