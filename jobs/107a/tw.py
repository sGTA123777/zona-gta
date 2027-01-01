import sys,json;sys.path.insert(0,"/home/claude/zona-gta/motor");from asr import transcribe
t,k,s=transcribe(sys.argv[1]+"_16.wav");w=[]
for a,b in zip(k,s):
    if a.startswith(" ") or not w:w.append([round(float(b),2),a.strip()])
    else:w[-1][1]+=a
json.dump(w,open(sys.argv[1]+".json","w"));print(w[-3:])
