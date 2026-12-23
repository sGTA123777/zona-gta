# música original de 91c: piano, chelo, cuerdas, corno, coro y timbales (FluidR3 GM, licencia MIT). 80 bpm, 21 s
import mido,random,subprocess
random.seed(4); TB=480; B=.75; tk=lambda t:int(round(t/B*TB)); EV=[]
P={0:0,1:48,2:42,3:60,4:52,5:47,6:46,7:49}
def n(ch,m,t,d,v): t=max(0,t+random.uniform(0,.012)*(ch==0)); EV.append((t,1,ch,m,int(v))); EV.append((t+d,0,ch,m,0))
def ac(ch,ms,t,d,v): [n(ch,m,t,d,v) for m in ms]
def exp(ch,t0,t1,a,b):
    for i in range(25): EV.append((t0+(t1-t0)*i/24,2,ch,11,int(a+(b-a)*i/24)))
# acto 1: solo
n(0,45,0,3,52); 
for t,m,v in [(0,76,66),(.75,72,52),(1.5,69,50),(2.25,71,48),(2.625,72,54),(3,74,66),(3.75,72,52),(4.5,69,56),(5.25,67,48)]: n(0,m,t,1.6,v)
n(0,52,.75,2,38); n(0,57,1.5,1.5,40); n(0,41,3,3,50); n(0,53,3.75,2,38); n(0,57,4.5,1.5,40)
exp(2,3,6,35,80); n(2,53,3,3,60)
# el carro: esperanza y caída
exp(1,6,7.6,30,105); exp(1,7.6,8.4,105,10); ac(1,[50,57,62,65,69],6,2.35,70); n(0,38,6,2.4,56)
for i,m in enumerate([62,65,69,74,77,74]): n(0,m,6+i*.375,1,50+i*4)
n(0,57,8.25,2.2,34); n(0,64,9,1.5,30)
# el chiflido (9.75) y la subida
exp(7,10.4,12,20,115); ac(7,[43,55,60,62,67],10.4,1.62,80)
for i,m in enumerate([67,72,74,79]): n(0,m,10.5+i*.375,.6,48+i*9)
# clímax: vuelve
def arriba(t,bajo,ms,mel,d=1.5,v=96):
    n(2,bajo,t,d,v); n(0,bajo,t,d,v); n(0,bajo-12,t,d,v-10); ac(1,ms,t,d+.12,v-4); ac(4,[m for m in ms if m>58],t,d+.12,v-26)
    for i in range(int(d/.1875)): n(0,ms[[0,2,1,3][i%4]%len(ms)]+12,t+i*.1875,.4,58+(i%4==0)*12)
    for (a,b,m) in mel: n(3,m,t+a,b,v+4); n(1,m+12,t+a,b,v)
for c in (1,3,4): EV.append((11.9,2,c,11,118))
arriba(12,48,[55,60,64,67],[(0,.75,67),(.75,.75,72)]); arriba(13.5,43,[55,59,62,67],[(0,1.12,74),(1.12,.38,72)]); arriba(15,45,[57,60,64,69],[(0,.75,76),(.75,.75,74)]); arriba(16.5,41,[53,60,65,69],[(0,1.5,79)],1.5,104)
for t,v in [(11.62,62),(11.81,78),(12,112),(13.5,92),(15,96),(16.31,84),(16.5,116)]: n(5,48 if t<13 else 43 if t<15 else 45 if t<16 else 41,t,1.2,v)
for i,m in enumerate([60,64,67,72,76,79,84]): n(6,m,11.72+i*.045,1.5,84)
# calma
exp(1,18,21,95,25); exp(7,18,21,90,20); ac(1,[48,55,60,64],18,3,66); ac(7,[60,64,67],18,3,56)
for t,m,v in [(18,76,70),(18.75,74,58),(19.5,72,64),(20.25,67,48)]: n(0,m,t,2,v)
n(0,36,18,3,56); n(0,48,18,3,50); n(0,55,18.75,2,40)
mf=mido.MidiFile(ticks_per_beat=TB); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=int(B*1e6)))
for c,p in P.items(): tr.append(mido.Message('program_change',channel=c,program=p)); tr.append(mido.Message('control_change',channel=c,control=91,value=80)); tr.append(mido.Message('control_change',channel=c,control=10,value=[64,44,78,84,64,64,40,90][c]))
u=0
for t,k,c,m,v in sorted(EV,key=lambda e:(tk(e[0]),e[1])):
    x=tk(t); tr.append(mido.Message('control_change',channel=c,control=m,value=v,time=x-u) if k==2 else mido.Message('note_on',channel=c,note=m,velocity=v if k else 0,time=x-u)); u=x
mf.save('/tmp/cine_91c/m.mid')
subprocess.run('fluidsynth -ni -g 0.7 -r 48000 -F /tmp/cine_91c/musica.wav -o synth.reverb.room-size=0.75 -o synth.reverb.level=0.7 /usr/share/sounds/sf2/FluidR3_GM.sf2 /tmp/cine_91c/m.mid',shell=True,capture_output=True)
