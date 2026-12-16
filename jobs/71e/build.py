import subprocess
S='/tmp/w71/v1.mp4'; F='/home/claude/zona-gta/motor/fonts/Anton-Regular.ttf'; X='/home/claude/zona-gta/motor/sfx/'
H=1270; W=1080
def esc(t): return t.replace("\\","\\\\").replace(":","\\:").replace("'","\u2019").replace(",","\\,").replace("%","\\%")
HE=[(9.96,10.5,"EH…",0),(10.58,11.0,"NO CREO",0),(11.0,11.4,"QUE ESTO",0),(11.4,11.85,"FUNCIONE,",1),(11.9,12.5,"JAY.",0)]
PA=[(18.54,18.9,"OJALÁ",0),(18.9,19.3,"NO NOS",0),(19.3,19.6,"METAMOS",0),(19.6,20.0,"EN BRONCAS",1),(20.0,20.75,"POR ESTO.",0)]
FL=[(27.58,27.9,"SÍ…",0),(27.9,28.3,"YA ME",0),(28.3,28.75,"QUIERO IR",0),(28.75,29.15,"DE AQUÍ,",1),(29.2,30.4,"JAY…",0)]
TA=[(36.88,37.45,"¿EN ESTO",0),(37.45,38.0,"ME QUIERES",0),(38.0,39.0,"LLEVAR?",1),(39.55,40.25,"NAH, BRO.",1),(40.35,41.6,"NO…",1)]
# a,b,cx,mute,label,subs,zoom,hold
segs=[
 (1.75,2.25,540,True,"",[],None,0),
 (2.55,3.05,540,True,"",[],None,0),
 (0.2,1.3,540,True,"",[],None,0),
 (5.6,6.95,640,True,"",[],None,0),
 (9.85,12.5,470,False,"¿HELICÓPTERO?",HE,None,0),
 (17.8,18.45,560,True,"¿PATRULLA?",[],None,0),
 (18.45,20.75,560,False,"¿PATRULLA?",PA,None,0),
 (24.7,25.7,380,True,"¿FLAMINGO?",[],None,0),
 (27.5,27.9,540,False,"¿FLAMINGO?",FL,(1.4,0.75),0),
 (27.9,29.45,540,False,"¿FLAMINGO?",FL,(1.15,0.8),0.9),
 (34.5,36.62,540,True,"¿UN TANQUE?",[],None,0),
 (36.75,39.5,540,False,"¿UN TANQUE?",TA,None,0),
 (39.5,40.95,540,False,"¿UN TANQUE?",TA,(1.3,1.0),0.4),
]
parts=[];T=0;starts=[]
for i,(a,b,cx,mute,lab,subs,zoom,hold) in enumerate(segs):
    x=max(0,min(1080-W,cx-W//2)); d=b-a
    y0=170 if i in (0,1,2) else 0; vf=f"crop=1080:{H}:0:{y0}"
    if zoom:
        s,yf=zoom; w2=int(1080*s)//2*2; h2=int(1920*s)//2*2
        w2=int(1080*s)//2*2; h2=int(H*s)//2*2; vf+=f",scale={w2}:{h2},crop=1080:{H}:(iw-1080)/2:(ih-{H})*{yf}"
    vf+=",pad=1080:1920:0:325:black,setsar=1,fps=30"
    if not lab:
        vf+=f",drawtext=fontfile={F}:text='{esc('¿En qué recoges a Lucia')}':fontsize=84:fontcolor=white:borderw=8:bordercolor=black:x=(w-tw)/2:y=70"
        vf+=f",drawtext=fontfile={F}:text='{esc('al salir de la cárcel?')}':fontsize=84:fontcolor=yellow:borderw=8:bordercolor=black:x=(w-tw)/2:y=175"
    else:
        pop = "'max(if(lt(t,0.15),170-t*300,125),60)'" if (segs[i-1][4]!=lab) else "125"
        vf+=f",drawtext=fontfile={F}:text='{esc(lab)}':fontsize={pop}:fontcolor=yellow:borderw=9:bordercolor=black:x=(w-tw)/2:y=95"
    for (s0,s1,tx,hl) in subs:
        t0=s0-a; t1=min(s1,b+hold+5)-a
        if t1<=0 or t0>=d+hold: continue
        t0=max(t0,0); col='yellow' if hl else 'white'
        vf+=f",drawtext=fontfile={F}:text='{esc(tx)}':fontsize='if(lt(t-{t0:.2f},0.1),max(90+(t-{t0:.2f})*400,90),130)':fontcolor={col}:borderw=10:bordercolor=black:x=(w-tw)/2:y=1680:enable='between(t,{t0:.2f},{t1:.2f})'"
    if hold: vf+=f",tpad=stop_mode=clone:stop_duration={hold}"
    pd=f",apad=pad_dur={hold}" if hold else ""
    if mute: af=f"volume=0{pd}"
    else: af=f"volume=1.8,afade=t=in:d=0.04{pd},afade=t=out:st={d+hold-0.2:.2f}:d=0.2"
    o=f'/tmp/w71/u{i}.mp4'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(a),'-t',f'{d:.2f}','-i',S,'-vf',vf,'-af',af+',aresample=48000','-ac','2','-t',f'{d+hold:.2f}',
                    '-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k',o],check=True)
    parts.append(o); starts.append(T); T+=d+hold
open('/tmp/w71/list5.txt','w').write(''.join(f"file '{o}'\n" for o in parts))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','/tmp/w71/list5.txt','-c','copy','/tmp/w71/cat5.mp4'],check=True)
cuts=starts[1:]
inp=['-i','/tmp/w71/cat5.mp4','-stream_loop','-1','-i','/home/claude/zona-gta/motor/musica_lib/funny.mp3']
fl=["[1]volume=0.14,atrim=0:%.2f[m]"%T]; labs=[]; k=2
def add(f,c,vol):
    global k
    inp.extend(['-i',X+f]); fl.append(f"[{k}]volume={vol},adelay={int(max(0,c)*1000)}|{int(max(0,c)*1000)}[s{k}]"); labs.append(f"[s{k}]"); k+=1
for c in cuts:
    if c in (starts[9],starts[12]): continue
    add('whoosh.mp3',c-0.15,1.6)
add('pop.mp3',0.05,1.0)
add('impact.mp3',starts[1],0.9); add('impact.mp3',starts[8],1.0); add('scratch.mp3',starts[8]+0.02,0.8); add('laugh.mp3',starts[9]+1.45,0.6)
add('riser.mp3',starts[10]+0.3,0.7); add('boom.mp3',starts[11]+0.05,0.8); add('impact.mp3',starts[12]+0.05,1.0)
fl.append(f"[0:a][m]{''.join(labs)}amix=inputs={2+len(labs)}:normalize=0,alimiter=limit=0.95,loudnorm=I=-12:TP=-1[a]")
subprocess.run(['ffmpeg','-loglevel','error','-y']+inp+['-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',f'{T:.2f}','/tmp/w71/short_71e.mp4'],check=True)
print([round(s,2) for s in starts],round(T,2))
