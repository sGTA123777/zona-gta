import cv2,os
from cortes import *
os.makedirs("f",exist_ok=True);[os.remove("f/"+x) for x in os.listdir("f")]
for clip in("trailer","grua","puente"):
    c=cv2.VideoCapture(clip+".mov");fps=c.get(5);w={}
    for j,(k,cl,t,x) in enumerate(L):
        if cl==clip:w.setdefault(int(round(t*fps)),[]).append((j,x))
    n=0
    while 1:
        ok,im=c.read()
        if not ok:break
        for j,x in w.get(n,[]):
            a=min(max(x-304,0),1920-608);cv2.imwrite(f"f/{j:04d}.png",cv2.getRectSubPix(im,(608,1080),(a+303.5,539.5)))
        n+=1
print(len(L),len(os.listdir("f")),ini,round(len(L)/FPS,2))
