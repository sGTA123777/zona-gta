import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ['TAA']='5'; os.environ['RAYOS']='1'
import escena_genio as G, cv2, numpy as np, bpy
from escena_zh import *
import escena_zh as Z
from comic3d import escena
W_,H_=640,760; Z.W,Z.H=W_,H_
q=sys.argv[1]; out=[]
F=dict(genio=G.genio,capitan=G.capitan,mar0=lambda:G.marinero(0),mar1=lambda:G.marinero(1),rad0=lambda:G.radista(0),rad1=lambda:G.radista(1),extra=lambda:G.extra(4,det=1,chaleco=True))[q]
lejos=len(sys.argv)>2
escena(W_,H_,.5 if False else Z.MU if hasattr(Z,'MU') else 1); p=F(); limpia(); cel((54,0,38))
for yaw,cab,ex in ((0,(0,0,0),{}),(38,(0,0,0),{}),(80,(0,0,0),{}),(-30,(16,0,-18),dict(cejas=.8,boca=.5)),(20,(-12,0,20),dict(cejas=-.9)),(5,(5,0,9),dict(parp=1))):
    camara(bpy.context.scene,(0,-3.4 if lejos else -1.35,1.30 if lejos else 1.66),(0,0,.98 if lejos else 1.56),50 if lejos else 62)
    p.pose(yaw=yaw,cab=cab,**ex); r=ren(p.n); f=np.full((H_,W_,3),(120,90,70),np.float32); a=r[...,3:].astype(np.float32)/255; out.append((f*(1-a)+r[...,:3]*a) if False else pegar(f,r,3))
cv2.imwrite(f'cerca_{q}.jpg',np.vstack([np.hstack(out[:3]),np.hstack(out[3:])]))
