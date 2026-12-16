import subprocess
S='/tmp/w71/v1.mp4'; F='/home/claude/zona-gta/motor/fonts/Anton-Regular.ttf'; X='/home/claude/zona-gta/motor/sfx/'
H=1270; W=1080
def esc(t): return t.replace("\\","\\\\").replace(":","\\:").replace("'","\u2019").replace(",","\\,").replace("%","\\%")
HE=[(9.96,10.5,"EH…",0),(10.58,11.0,"NO CREO",0),(11.0,11.4,"QUE ESTO",0),(11.4,11.85,"FUNCIONE,",1),(11.9,13.0,"JAY.",0)]
PA=[(18.54,18.9,"OJALÁ",0),(18.9,19.3,"NO NOS",0),(19.3,19.6,"METAMOS",0),(19.6,20.0,"EN BRONCAS",1),(20.0,20.75,"POR ESTO.",0)]
FL=[(27.58,27.9,"SÍ…",0),(27.9,28.3,"YA ME",0),(28.3,28.75,"QUIERO IR",0),(28.75,29.15,"DE AQUÍ,",1),(29.2,30.4,"JAY…",0)]
TA=[(36.88,37.45,"¿EN ESTO",0),(37.45,38.0,"ME QUIERES",0),(38.0,39.0,"LLEVAR?",1),(39.55,40.25,"NAH, BRO.",1),(40.35,41.6,"NO…",1)]
# a,b,cx,mute,label,subs,zoom,hold
segs=[
 (9.85,12.3,470,False,"HELICÓPTERO",HE,None,0.6),
 (17.8,18.45,560,True,"PATRULLA",[],None,0),
 (18.45,20.75,560,False,"PATRULLA",PA,None,0.55),
 (34.5,36.62,540,True,"TANQUE",[],None,0),
 (36.75,39.5,540,False,"TANQUE",TA,None,0),
 (39.5,40.95,540,False,"TANQUE",TA,(1.3,1.0),0.6),
 (24.7,25.7,380,True,"FLAMINGO",[],None,0),
 (27.45,28.4,540,False,"FLAMINGO",FL,(1.4,0.75),0),
 (28.4,29.45,540,False,"FLAMINGO",FL,(1.15,0.8),1.0),
]
parts=[];T=0;starts=[]
for i,(a,b,cx,mute,lab,subs,zoom,hold) in enumerate(segs):
    x=max(0,min(1080-W,cx-W//2)); d=b-a
    y0=0; vf=f"crop=1080:{H}:0:{y0}"
    if zoom:
        s,yf=zoom; w2=int(1080*s)//2*2; h2=int(1920*s)//2*2
        w2=int(1080*s)//2*2; h2=int(H*s)//2*2; vf+=f",scale={w2}:{h2},crop=1080:{H}:(iw-1080)/2:(ih-{H})*{yf}"
    vf+=",pad=1080:1920:0:325:black,setsar=1,fps=30"+(f",tpad=stop_mode=clone:stop_duration={hold}" if hold else "")
    if i==0:
        vf+=f",drawtext=fontfile={F}:text='{esc('¿En qué recoges a Lucia')}':fontsize=74:fontcolor=white:borderw=7:bordercolor=black:x=(w-tw)/2:y=28"
        vf+=f",drawtext=fontfile={F}:text='{esc('al salir de la cárcel?')}':fontsize=74:fontcolor=yellow:borderw=7:bordercolor=black:x=(w-tw)/2:y=112"
    if lab:
        pop = "'max(if(lt(t,0.15),170-t*300,125),60)'" if (i==0 or segs[i-1][4]!=lab) else "125"
        vf+=f",drawtext=fontfile={F}:text='{esc(lab)}':fontsize={pop}:fontcolor=yellow:borderw=9:bordercolor=black:x=(w-tw)/2:y='if(eq({i},0),198,85)'"
    for (s0,s1,tx,hl) in subs:
        t0=s0-a; t1=min(s1,b+hold+5)-a
        if t1<=0 or t0>=d+hold: continue
        t0=max(t0,0); col='yellow' if hl else 'white'
        vf+=f",drawtext=fontfile={F}:text='{esc(tx)}':fontsize='if(lt(t-{t0:.2f},0.1),max(90+(t-{t0:.2f})*400,90),130)':fontcolor={col}:borderw=10:bordercolor=black:x=(w-tw)/2:y=1680:enable='between(t,{t0:.2f},{t1:.2f})'"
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
    if c in (starts[5],starts[8]): continue
    add('whoosh.mp3',c-0.15,1.6)
add('riser.mp3',starts[3]+0.3,0.6); add('boom.mp3',starts[4]+0.05,0.8); add('scratch.mp3',starts[7],0.8); add('laugh.mp3',starts[8]+1.2,0.6)
fl.append(f"[0:a][m]{''.join(labs)}amix=inputs={2+len(labs)}:normalize=0,alimiter=limit=0.95,loudnorm=I=-12:TP=-1[a]")
subprocess.run(['ffmpeg','-loglevel','error','-y']+inp+['-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',f'{T:.2f}','/tmp/w71/base_71i.mp4'],check=True)
print([round(s,2) for s in starts],round(T,2))

# ---- capa de app de citas: barra de paciencia + sellos + texto final
ts1=starts[0]+(12.2-9.85); ts2=starts[2]+(20.4-18.45); ts3=starts[5]+0.1; ts4=starts[8]+(29.45-28.4)-0.15
ends=[starts[1],starts[3],starts[6],T]
vf=["null"]
chain="[0:v]"+",".join(vf)+"[b0]"
st=[('rech',ts1,ends[0]),('rech',ts2,ends[1]),('nilo',ts3,ends[2]),('match',ts4,ends[3])]
inp=['-i','/tmp/w71/base_71i.mp4']; fc=[chain]; cur='b0'; k=1
for n,a,b in st:
    inp+=['-i',f'/tmp/w71/st/{n}_b.png','-i',f'/tmp/w71/st/{n}.png']
    fc.append(f"[{cur}][{k}]overlay=x=(W-w)/2:y=930-h/2:enable='between(t,{a:.2f},{a+0.09:.2f})'[o{k}]")
    fc.append(f"[o{k}][{k+1}]overlay=x=(W-w)/2:y=930-h/2:enable='between(t,{a+0.09:.2f},{b:.2f})'[o{k+1}]")
    cur=f'o{k+1}'; k+=2
sf=[('impact.mp3',ts1,1.0),('impact.mp3',ts2,1.0),('impact.mp3',ts3,1.0),('ding.mp3',ts4,1.0)]
fa=[]
for f,a,v in sf:
    inp+=['-i',X+f]; fa.append(f"[{k}]volume={v},adelay={int(a*1000)}|{int(a*1000)}[x{k}]"); k+=1
fc+=fa; fc.append("[0:a]"+"".join(f"[x{j}]" for j in range(k-len(sf),k))+f"amix=inputs={1+len(sf)}:normalize=0,alimiter=limit=0.95[a]")
subprocess.run(['ffmpeg','-loglevel','error','-y']+inp+['-filter_complex',';'.join(fc),'-map',f'[{cur}]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k','-t',f'{T:.2f}','/tmp/w71/short_71i.mp4'],check=True)
print('stamps',[round(x,2) for x in (ts1,ts2,ts3,ts4)])
