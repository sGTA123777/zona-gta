import sys,os,cv2
P="/home/claude/s104/";sys.path.insert(0,"/home/claude/sr");os.chdir("/home/claude/sr");import sr
for x in sorted(os.listdir(P+"f")):
    if os.path.exists(P+"u/"+x):continue
    a=cv2.imread(P+"f/"+x);y=cv2.resize(sr.sr(cv2.resize(a,(456,810),interpolation=cv2.INTER_AREA)),(1080,1920),interpolation=cv2.INTER_AREA)
    l=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4);cv2.imwrite(P+"tmp.png",cv2.addWeighted(y,.8,l,.2,0));os.rename(P+"tmp.png",P+"u/"+x)
