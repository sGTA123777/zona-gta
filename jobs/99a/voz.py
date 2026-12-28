import numpy as np, soundfile as sf, subprocess, json, sys, difflib
sys.path.insert(0,"/home/claude/zona-gta/motor"); from asr import transcribe
sr=48000
def pal(f):
    t,k,s=transcribe(f); w=[]
    for a,b in zip(k,s):
        if a.startswith(" ") or not w: w.append([b,a.strip()])
        else: w[-1][1]+=a
    return w
def lee(f,v=1.): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-af",f"highpass=f=75,atempo={v}","-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
env=lambda x:np.sqrt(np.convolve(x**2,np.ones(960)/960,"same"))
if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1]=="oye":
    for f,a,d in(("voz/t2.wav",float(x),float(y)) for x,y in [z.split(":") for z in sys.argv[2:]]):
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",str(d),"-i",f,"c.wav"]); print(a,"".join(transcribe("c.wav")[1]))
