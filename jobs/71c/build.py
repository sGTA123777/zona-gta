import subprocess
S='/tmp/w71/v1.mp4'; F='/home/claude/zona-gta/motor/fonts/Anton-Regular.ttf'; X='/home/claude/zona-gta/motor/sfx/'
H=1260; W=int(H*9/16)//2*2
def esc(t): return t.replace("\\","\\\\").replace(":","\\:").replace("'","\u2019").replace(",","\\,").replace("%","\\%")
# a,b,cx,mute,label,subs(rel),zoom(scale,yfrac),hold
Z=None
segs=[
 (0.0,2.9,470,True,"",[],Z,0),
 (5.2,6.6,640,True,"",[],Z,0),
 (7.2,8.0,540,True,"",[],Z,0),
 (10.0,12.35,470,False,"¿HELICÓPTERO?",[(0.0,0.8,"EH… NO CREO"),(0.8,1.7,"QUE ESTO FUNCIONE,"),(1.7,2.35,"JAY.")],Z,0),
 (17.8,18.6,560,True,"¿PATRULLA?",[],Z,0),
 (18.6,19.3,560,False,"¿PATRULLA?",[(0.0,0.7,"OJALÁ NO NOS")],Z,0),
 (19.3,20.6,560,False,"¿PATRULLA?",[(0.0,0.7,"METAMOS EN BRONCAS"),(0.7,1.3,"POR ESTO.")],(1.35,0.72),0),
 (25.0,26.0,380,True,"¿FLAMINGO?",[],Z,0),
 (27.45,28.2,615,False,"¿FLAMINGO?",[(0.05,0.75,"SÍ… YA ME")],Z,0),
 (28.2,29.45,615,False,"¿FLAMINGO?",[(0.0,0.6,"QUIERO IR"),(0.6,1.25,"DE AQUÍ, JAY…")],(1.25,1.0),0.8),
 (35.2,36.4,640,True,"¿UN TANQUE?",[],Z,0),
 (37.0,40.95,640,False,"¿UN TANQUE?",[(0.0,0.9,"¿EN ESTO"),(0.9,1.9,"ME QUIERES LLEVAR?"),(1.9,3.0,"NAH, BRO."),(3.0,3.95,"NO…")],Z,0.6),
]
parts=[];T=0;starts=[]
for i,(a,b,cx,mute,lab,subs,zoom,hold) in enumerate(segs):
    x=max(0,min(1080-W,cx-W//2)); d=b-a
    vf=f"crop={W}:{H}:{x}:0,scale=1080:1920:flags=lanczos"
    if zoom:
        s,yf=zoom; w2=int(1080*s)//2*2; h2=int(1920*s)//2*2
        vf+=f",scale={w2}:{h2},crop=1080:1920:(iw-1080)/2:(ih-1920)*{yf}"
    vf+=",setsar=1,fps=30"
    if not lab: vf+=f",drawtext=fontfile={F}:text='{esc('¿En qué recoges a Lucia')}':fontsize=70:fontcolor=white:borderw=7:bordercolor=black:x=(w-tw)/2:y=150"
    if not lab: vf+=f",drawtext=fontfile={F}:text='{esc('al salir de la cárcel?')}':fontsize=70:fontcolor=white:borderw=7:bordercolor=black:x=(w-tw)/2:y=235"
    if lab:
        pop = "'if(lt(t,0.15),170-t*300,125)'" if (i==0 or segs[i-1][4]!=lab) else "125"
        vf+=f",drawtext=fontfile={F}:text='{esc(lab)}':fontsize={pop}:fontcolor=yellow:borderw=8:bordercolor=black:x=(w-tw)/2:y=190"
    for (t0,t1,tx) in subs:
        vf+=f",drawtext=fontfile={F}:text='{esc(tx)}':fontsize='if(lt(t-{t0},0.08),max(70+(t-{t0})*300\,70),94)':fontcolor=white:borderw=9:bordercolor=black:x=(w-tw)/2:y=1180:enable='between(t,{t0},{t1})'"
    if hold: vf+=f",tpad=stop_mode=clone:stop_duration={hold}"
    pd=f",apad=pad_dur={hold}" if hold else ""
    if mute: af=f"volume=0{pd}"
    else: af=f"volume=1.7,afade=t=in:d=0.05{pd},afade=t=out:st={d+hold-0.15:.2f}:d=0.15"
    o=f'/tmp/w71/q{i}.mp4'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(a),'-t',f'{d:.2f}','-i',S,'-vf',vf,'-af',af+',aresample=48000','-ac','2','-t',f'{d+hold:.2f}',
                    '-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k',o],check=True)
    parts.append(o); starts.append(T); T+=d+hold
open('/tmp/w71/list3.txt','w').write(''.join(f"file '{o}'\n" for o in parts))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','/tmp/w71/list3.txt','-c','copy','/tmp/w71/cat3.mp4'],check=True)
# voice subtitles burned on top of intro via second pass
VS=[(0.15,0.75,"FUI POR LUCIA"),(0.75,1.4,"A LA CÁRCEL…"),(1.6,2.15,"Y QUISE VER"),(2.15,2.9,"EN QUÉ SE SUBÍA"),(3.05,3.65,"PÓNGANLE ATENCIÓN"),(3.65,4.3,"A LO QUE DICE")]
vf=",".join(f"drawtext=fontfile={F}:text='{esc(tx)}':fontsize='if(lt(t-{a},0.08),max(70+(t-{a})*300\,70),94)':fontcolor=white:borderw=9:bordercolor=black:x=(w-tw)/2:y=1180:enable='between(t,{a},{b})'" for a,b,tx in VS)
cuts=[starts[i] for i in range(1,len(segs)) if segs[i][4]!=segs[i-1][4] or i in (1,2)]
inp=['-i','/tmp/w71/cat3.mp4','-i','/tmp/w71/voz.mp3','-stream_loop','-1','-i','/home/claude/zona-gta/motor/musica_lib/funny.mp3']
fl=["[1]volume=1.5,adelay=150|150[v]","[2]volume=0.13,atrim=0:%.2f[m]"%T]
k=3; labs=[]
for c in cuts:
    inp+=['-i',X+'whoosh.mp3']; fl.append(f"[{k}]volume=1.7,adelay={int(max(0,c-0.15)*1000)}|{int(max(0,c-0.15)*1000)}[s{k}]"); labs.append(f"[s{k}]"); k+=1
for c,f,vol in [(starts[6],'impact.mp3',0.8),(starts[9],'scratch.mp3',0.7),(starts[9]+1.0,'laugh.mp3',0.4),(starts[11]+1.9,'boom.mp3',0.7)]:
    inp+=['-i',X+f]; fl.append(f"[{k}]volume={vol},adelay={int(c*1000)}|{int(c*1000)}[s{k}]"); labs.append(f"[s{k}]"); k+=1
fl.append(f"[0:a][v][m]{''.join(labs)}amix=inputs={3+len(labs)}:normalize=0,alimiter=limit=0.95,loudnorm=I=-12:TP=-1[a]")
fl.append(f"[0:v]{vf}[vv]")
subprocess.run(['ffmpeg','-loglevel','error','-y']+inp+['-filter_complex',';'.join(fl),'-map','[vv]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k','-t',f'{T:.2f}','/tmp/w71/short_71c.mp4'],check=True)
print([round(s,2) for s in starts],round(T,2))
