import subprocess
S='/tmp/w71/v1.mp4'; F='/home/claude/zona-gta/motor/fonts/Anton-Regular.ttf'; X='/home/claude/zona-gta/motor/sfx/'
H=1260; W=int(H*9/16)//2*2
# (start,end,cx,top_word,sub,sub_from(rel),mute)
segs=[      (10.0,12.35,470,"¿HELICÓPTERO?","Eh… no creo que esto funcione, Jay.",0.0,False),
      (18.6,20.6,560,"¿PATRULLA?","Ojalá no nos metamos en broncas por esto.",0.0,False),
      (37.0,40.95,640,"¿UN TANQUE?","¿En esto me quieres llevar? No, bro. No…",0.1,False),
      (27.45,29.45,615,"FLAMINGO","Sí… ya me quiero ir de aquí, Jay…",0.05,False)]
def esc(t): return t.replace("\\","\\\\").replace(":","\\:").replace("'","\u2019").replace(",","\\,")
parts=[]
for i,(a,b,cx,top,sub,sf,mute) in enumerate(segs):
    x=max(0,min(1080-W,cx-W//2)); d=b-a
    col='yellow' if i==3 else 'white'
    zp=(",scale=1188:2112,crop=1080:1920:(iw-1080)/2:ih-1920" if i==3 else "")
    vf=(f"crop={W}:{H}:{x}:0,scale=1080:1920:flags=lanczos{zp},setsar=1,fps=30,"
        f"drawtext=fontfile={F}:text='{esc('Pasando por Lucia a la cárcel en…')}':fontsize=62:fontcolor=white:borderw=6:bordercolor=black:x=(w-tw)/2:y=170,"
        f"drawtext=fontfile={F}:text='{esc(top)}':fontsize='if(lt(t,0.18),150-t*233,108)':fontcolor={col}:borderw=8:bordercolor=black:x=(w-tw)/2:y=250")
    if sub:
        vf+=f",drawtext=fontfile={F}:text='{esc(sub)}':fontsize=54:fontcolor=white:borderw=5:bordercolor=black:box=1:boxcolor=black@0.45:boxborderw=18:x=(w-tw)/2:y=1590:enable='gte(t,{sf})'"
    if i==3: vf+=",tpad=stop_mode=clone:stop_duration=0.5"
    o=f'/tmp/w71/p{i}.mp4'
    af="volume=0" if mute else (f"volume=1.6,afade=t=in:d=0.05,apad=pad_dur=0.5,afade=t=out:st={d+0.1:.2f}:d=0.4" if i==3 else f"volume=1.6,afade=t=in:d=0.05,afade=t=out:st={d-0.12:.2f}:d=0.12")
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(a),'-t',f'{d:.2f}','-i',S,'-vf',vf,'-af',af+',aresample=48000','-ac','2',
                    '-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k',o],check=True)
    parts.append((o,d+(0.5 if i==3 else 0)))
open('/tmp/w71/list.txt','w').write(''.join(f"file '{o}'\n" for o,_ in parts))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','/tmp/w71/list.txt','-c','copy','/tmp/w71/cat.mp4'],check=True)
# sfx: whoosh at cuts, boom at flamingo
t=0; cuts=[]
for _,d in parts: cuts.append(t); t+=d
inputs=['-i','/tmp/w71/cat.mp4','-i',X+'boom.mp3']+sum([['-i',X+'whoosh.mp3'] for _ in cuts[1:3]],[])+['-i',X+'scratch.mp3','-i',X+'laugh.mp3']
fl=[f"[1]volume=0.6,adelay=0|0[s0]"]
for k,c in enumerate(cuts[1:3]): fl.append(f"[{k+2}]volume=1.1,adelay={int(max(0,c-0.15)*1000)}|{int(max(0,c-0.15)*1000)}[w{k}]")
fl.append(f"[4]volume=0.9,adelay={int(cuts[3]*1000)}|{int(cuts[3]*1000)}[b]")
fl.append(f"[5]volume=0.45,adelay={int((cuts[3]+1.35)*1000)}|{int((cuts[3]+1.35)*1000)}[l]")
fl.append("[0:a][s0][w0][w1][b][l]amix=inputs=6:normalize=0,alimiter=limit=0.95,loudnorm=I=-12:TP=-1[a]")
subprocess.run(['ffmpeg','-loglevel','error','-y']+inputs+['-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',f'{t:.2f}','/tmp/w71/short_71b.mp4'],check=True)
print(cuts,t)
