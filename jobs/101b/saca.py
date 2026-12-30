import cv2,numpy as np
from cortes import *
c=cv2.VideoCapture("/home/claude/s101/moto_raw.mov");want={}
for j,(n,i,t) in enumerate(L): want.setdefault(int(round(t*60)),[]).append(j)
k=0
while 1:
    ok,im=c.read()
    if not ok:break
    for j in want.get(k,[]):
        x,y,w,h=caja(L[j][2]);A=np.float32([[608/w,0,-x*608/w],[0,1080/h,-y*1080/h]])
        cv2.imwrite(f"f/{j:04d}.png",cv2.warpAffine(im,A,(608,1080),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE))
    k+=1
print(len(L),[ (n,sum(1 for a in L if a[0]==n)) for n,*_ in S])
