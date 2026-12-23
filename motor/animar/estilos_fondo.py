import cv2, numpy as np
W,H=540,960; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); R=np.random.default_rng(4)
def grad(a,b): t=(yy/H)[...,None]; return np.float32(a)*(1-t)+np.float32(b)*t
def bg(n):
    if n=='A':
        f=grad((38,190,250),(20,96,236)); an=np.arctan2(yy-520,xx-270); f=f*(1-.16*((np.floor(an/(np.pi/11))%2)[...,None])); d=((xx+yy)%14-7)**2+((xx-yy)%14-7)**2; k=np.clip((yy/H-.45)*46,0,40); f[d<k]=(16,70,214); return f
    if n=='B':
        f=grad((96,46,82),(58,30,150)); f+=np.exp(-(((xx-300)/230)**2+((yy-380)/330)**2))[...,None]*np.float32((60,110,190)); 
        for y,c in ((640,(235,235,240)),(716,(60,60,225)),(792,(230,130,70))): cv2.line(f,(0,y+16),(W,y-16),(20,14,30),16,cv2.LINE_AA); cv2.line(f,(0,y+14),(W,y-18),c,8,cv2.LINE_AA)
        return f
    if n=='C':
        f=grad((150,196,214),(86,132,170)); 
        for _ in range(900): x,y=R.integers(0,W),R.integers(0,H); a=R.normal(-.5,.3); l=R.integers(20,70); q=float(R.normal(0,13)); c=f[y,x]+q; cv2.line(f,(int(x),int(y)),(int(x+l*np.cos(a)),int(y+l*np.sin(a))),tuple(map(float,c)),int(R.integers(5,16)),cv2.LINE_AA)
        return cv2.GaussianBlur(f,(0,0),1)
    f=grad((22,14,16),(8,6,10)); c=np.exp(-(((xx-330)/150)**2+((yy-250)/420)**2)); f+=c[...,None]*np.float32((40,44,150)); return f
out=[]
F=cv2.FONT_HERSHEY_DUPLEX
for z in (0,1):
    row=[]
    for i,n in enumerate('ABCD'):
        q=cv2.imread(f'est/_{n}{z}.png',-1).astype(np.float32); a=q[...,3:]/255; f=bg(n)
        if n in 'AB': m=cv2.dilate(a[...,0],np.ones((7,7)))[...,None]; f=f*(1-m)+np.float32((250,250,250) if n=='A' else (18,12,26))*m
        f=f*(1-a)+q[...,:3]*(a>0)*np.clip(a,0,1)/np.maximum(a,1e-3)*a
        if n=='C': f+=cv2.GaussianBlur(R.normal(0,1,(H,W)).astype(np.float32),(0,0),1)[...,None]*9
        if n=='D': f+=R.normal(0,5,(H,W,1)).astype(np.float32)
        v=1-.35*(((xx/W-.5)**2+(yy/H-.5)**2)/.5)[...,None]; f=np.clip(f*v,0,255).astype(np.uint8)
        if z==0: cv2.circle(f,(64,64),42,(255,255,255),-1,cv2.LINE_AA); cv2.putText(f,str(i+1),(46,83),F,1.8,(20,20,20),4,cv2.LINE_AA)
        row.append(cv2.copyMakeBorder(f,8,8,8,8,cv2.BORDER_CONSTANT,value=(255,255,255)))
    out.append(np.hstack(row))
cv2.imwrite('/home/claude/entrega/4 estilos.png',np.vstack(out))
