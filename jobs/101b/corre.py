import sys,os,cv2;sys.path.insert(0,"/home/claude/sr");os.chdir("/home/claude/sr");import sr
n=len(os.listdir("/home/claude/s102/f"))
for j in range(n):
    o=f"/home/claude/s102/u/{j:04d}.png"
    if os.path.exists(o):continue
    a=cv2.imread(f"/home/claude/s102/f/{j:04d}.png");y=sr.sr(a)
    if j==n-1: cv2.imwrite("/home/claude/s102/ultimo4x.png",y)
    y=cv2.resize(y,(1080,1920),interpolation=cv2.INTER_AREA);l=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(o+".tmp.png",cv2.addWeighted(y,.75,l,.25,0));os.rename(o+".tmp.png",o)
