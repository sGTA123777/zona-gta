import cv2,numpy as np,subprocess,sys,cairocffi as C
from scipy.interpolate import PchipInterpolator
W,H=1080,1920; FPS=60; D=float(open("dur.txt").read()); N=round(D*FPS)
z=np.load("figs.npz"); FS=[z[f"F{i}"] for i in(1,2,3,4)]; A,B=FS[0],FS[1]; a=z["a"]; base=cv2.imread("base.png")
rs=lambda x,s:cv2.resize(x,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
rng=np.random.default_rng(3)
def comp(bg,img,al,x,y):
    h,w=img.shape[:2]; X0,Y0=max(x,0),max(y,0); X1,Y1=min(x+w,bg.shape[1]),min(y+h,bg.shape[0])
    if X1<=X0 or Y1<=Y0: return
    k=al[Y0-y:Y1-y,X0-x:X1-x].astype(np.uint16)[...,None]; s=img[Y0-y:Y1-y,X0-x:X1-x]; d=bg[Y0:Y1,X0:X1]
    d[:]=((s*k+d*(255-k)+127)//255).astype(np.uint8)
def sombra(bg,x,y,w,h,r,o,dx,dy):
    m=np.zeros((H//4,W//4),np.float32); cv2.rectangle(m,((x+dx)//4,(y+dy)//4),((x+w+dx)//4,(y+h+dy)//4),1,-1); m=cv2.GaussianBlur(m,(0,0),r/4); m=cv2.resize(m,(W,H))[...,None]
    bg[:]=(bg*(1-o*m)).astype(np.uint8)
# mesa
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); luz=1.0-.17*np.clip(np.hypot((xx-420)/1100,(yy-650)/1500),0,1.2)**1.6
fondo=np.dstack([luz*236,luz*232,luz*231])+cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[...,None]*3.2; fondo=np.clip(fondo,0,255).astype(np.uint8)
def carta(fig,s,bgcol,b):
    f=rs(fig,s); al=rs(a,s); h,w=al.shape; c=np.full((h+2*b,w+2*b,3),250,np.uint8); g=np.linspace(0,1,h)[:,None,None]
    c[b:b+h,b:b+w]=(np.array(bgcol[0])*(1-g)+np.array(bgcol[1])*g).astype(np.uint8); comp(c,f,al,b,b); return c
S1=.197; b1=9; CW=510; ops=[]
for q in FS:
    c=carta(q,S1,((255,247,250),(250,240,247)),0); h_,w_=c.shape[:2]; K_=np.full((h_+2*b1,CW,3),250,np.uint8); K_[b1:-b1,b1:-b1]=(255,246,250); x_=(CW-w_)//2+22; g=np.linspace(0,1,h_)[:,None,None]
    K_[b1:-b1,b1:-b1]=(np.array((255,247,250))*(1-g)+np.array((250,240,247))*g).astype(np.uint8); K_[b1:-b1,x_:x_+w_]=c; ops.append(K_)
OH=ops[0].shape[0]; POS=[(22,118),(W-22-CW,118),(22,118+OH+14),(W-22-CW,118+OH+14)]
for c,(x,y) in zip(ops,POS):
    sombra(fondo,x,y,CW,OH,16,.28,5,8); fondo[y:y+OH,x:x+CW]=c
# hoja grande en un solo color
S=.452; X0,YB=74,852
g=cv2.cvtColor(base,cv2.COLOR_BGR2GRAY); ga,gb=[cv2.cvtColor(q,cv2.COLOR_BGR2GRAY) for q in(FS[2],FS[3])]; g=np.where(cv2.absdiff(ga,gb)>6,cv2.addWeighted(ga,.5,gb,.5,0),g); inv=cv2.GaussianBlur(255-g,(0,0),9); dod=cv2.divide(g,255-inv,scale=256); 
L=np.clip((g/255.)**.62*1.25,0,1)*.62+(dod/255.)*.38; ed=cv2.dilate(cv2.Canny(cv2.GaussianBlur(g,(0,0),1.6),28,70),np.ones((2,2),np.uint8)); L=np.clip(L-cv2.GaussianBlur(ed,(0,0),.8)/255.*.35,0,1)
c0,c1,c2=np.array([88,22,46.]),np.array([205,86,132.]),np.array([255,226,240.]); L=L[...,None]
mono=np.where(L<.5,c0+(c1-c0)*L*2,c1+(c2-c1)*(L*2-1)).astype(np.uint8)
b=14; G=carta(mono,S,((250,205,232),(236,170,214)),b); gh,gw=G.shape[:2]; al=rs(a,S)
sol=np.zeros((gh,gw),np.float32); cv2.circle(sol,(int(gw*.60),int(gh*.42)),285,1,-1,cv2.LINE_AA)
for i in range(7): y=int(gh*.42)+40+i*36; cv2.rectangle(sol,(0,y),(gw,y+6+i*3),0,-1)
fa=np.zeros((gh,gw),np.float32); fa[b:-b,b:-b]=al/255.; k=(sol*(1-fa)*.55)[...,None]; G=(G*(1-k)+np.array([255,238,248])*k).astype(np.uint8)
sombra(fondo,X0-b,YB-b,gw,gh,26,.34,8,14); fondo[YB-b:YB-b+gh,max(X0-b,0):X0-b+gw]=G
col=carta(FS[2],S,((255,253,254),(250,244,249)),0)
# numeros
su=C.ImageSurface(C.FORMAT_ARGB32,W,H); cx=C.Context(su); cx.select_font_face("Poppins",0,1)
for n,(x,y),cc in zip("1234",POS,((1,.42,.05),(.45,.16,.95),(.0,.62,.42),(.93,.12,.42))):
    x+=52; y+=OH-50
    cx.new_path()
    for r,f in((45,(0,0,0,.18)),(43,(1,1,1,1)),(37,cc+(1,))): cx.arc(x+(3 if r==45 else 0),y+(6 if r==45 else 0),r,0,7); cx.set_source_rgba(*f); cx.fill()
    cx.set_font_size(52); e=cx.text_extents(n); cx.move_to(x-e[2]/2-e[0],y-e[3]/2-e[1]); cx.set_source_rgb(1,1,1); cx.show_text(n); cx.new_path()
su.flush(); q=np.frombuffer(su.get_data(),np.uint8).reshape(H,W,4); fondo=np.clip(fondo*(1-q[...,3:]/255.)+q[...,:3],0,255).astype(np.uint8)
# mano
h=cv2.imread("hand_raw.png")[2:1114].astype(np.float32); v=h[...,1]-np.maximum(h[...,0],h[...,2]); ha=np.clip(1-(v-12)/70,0,1); ha=cv2.GaussianBlur(cv2.erode(ha,np.ones((5,5))),(0,0),.9); h[...,1]=np.minimum(h[...,1],h[...,0]*.35+h[...,2]*.62)
hb,ab=h[-70:],ha[-70:]; e=cv2.resize(hb,(h.shape[1],450),interpolation=cv2.INTER_CUBIC); e2=cv2.GaussianBlur(e,(0,0),13)+cv2.GaussianBlur(rng.normal(0,1,e.shape[:2]).astype(np.float32),(0,0),1.1)[...,None]*9; u=np.clip(np.arange(450)/60,0,1)[:,None,None]**.7; h=np.vstack([h[:-70],(e*(1-u)+e2*u).astype(np.float32)]); ha=np.vstack([ha[:-70],cv2.resize(ab,(ha.shape[1],450))])
ha[:200]=0; h=np.clip(h,0,255); HS=1.12; h=cv2.resize(h.astype(np.uint8),None,fx=HS,fy=HS,interpolation=cv2.INTER_CUBIC); ha=cv2.resize(ha,None,fx=HS,fy=HS); PX,PY=156*HS,235*HS
R=115; K=[(0,640,420),(.5,665,405),(1.05,1010,150),(1.4,1090,110),(2.0,1590,600),(2.55,1625,640),(3.2,1840,900),(3.85,1720,1370),(4.45,1400,1270),(4.62,1290,1080),(4.95,1040,500),(5.3,900,250),(6.0,800,900),(6.5,620,1340),(6.68,480,1440),(6.95,20,1140),(7.25,60,800),(7.7,470,510),(8.0,640,420)]
T=np.array([k[0] for k in K])*D/8; fx=PchipInterpolator(T,[k[1] for k in K]); fy=PchipInterpolator(T,[k[2] for k in K])
w0=2*np.pi/D
def cuadro(n):
    t=(n%N)/FPS; f=fondo.copy()
    def lens(t): return X0+float(fx(t))*S+3*np.sin(5*w0*t)+2*np.sin(11*w0*t+1), YB+float(fy(t))*S+3*np.sin(7*w0*t+2)
    x,y=lens(t); x2,_=lens((t-.05)%D); ang=np.clip((x-540)*-.016+(x-x2)*.10,-13,13)+1.2*np.sin(3*w0*t)
    M=cv2.getRotationMatrix2D((0,0),ang,1); M[:,2]=(x,y); M=np.vstack([M,[0,0,1]])@np.array([[1,0,-PX],[0,1,-PY+R-34],[0,0,1.]]); M=M[:2]
    hh=cv2.warpAffine(h,M,(W,H),flags=cv2.INTER_LINEAR); aa=cv2.warpAffine(ha,M,(W,H)); 
    # sombras de mano y lupa
    s4=cv2.resize(aa,(W//4,H//4)); cv2.circle(s4,(int(x/4),int(y/4)),R//4,1,-1); s4=cv2.GaussianBlur(cv2.warpAffine(s4,np.float32([[1,0,4],[0,1,6]]),(W//4,H//4)),(0,0),5); f=cv2.multiply(f,cv2.merge([1-.40*cv2.resize(s4,(W,H))]*3),dtype=cv2.CV_8U)
    k=(aa*255).astype(np.uint8); comp(f,hh,k,0,0)
    # disco de papel con el color real
    r=R+14; ix,iy=int(np.floor(x)),int(np.floor(y)); p=np.full((2*r+1,2*r+1,3),252,np.uint8); 
    sx,sy=ix-r-X0,iy-r-YB; ch,cw=col.shape[:2]; u0,v0,u1,v1=max(sx,0),max(sy,0),min(sx+2*r+1,cw),min(sy+2*r+1,ch)
    if u1>u0 and v1>v0: p[v0-sy:v1-sy,u0-sx:u1-sx]=col[v0:v1,u0:u1]
    fr=(x-ix,y-iy); m=np.zeros((2*r+1,2*r+1),np.uint8); c=(int((r+fr[0])*16),int((r+fr[1])*16)); cv2.circle(m,c,(R-9)*16,255,-1,cv2.LINE_AA,4); m=m[...,None]/255.; p=(p*m+np.array([253,251,252])*(1-m)).astype(np.uint8)
    o=np.zeros((2*r+1,2*r+1),np.uint8); cv2.circle(o,c,R*16,255,-1,cv2.LINE_AA,4); comp(f,p,o,ix-r,iy-r); cv2.circle(f,(int(x*16),int(y*16)),(R-9)*16,(214,206,212),1,cv2.LINE_AA,4)
    Z=1.022; M=cv2.getRotationMatrix2D((540,900),.28*np.sin(2*w0*t+.5),Z); M[0,2]+=3.2*np.sin(3*w0*t)+1.5*np.sin(8*w0*t); M[1,2]+=3*np.sin(2*w0*t+1)+1.4*np.sin(9*w0*t)
    return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
if __name__=="__main__":
    if sys.argv[1]=="k":
        cv2.imwrite("K.jpg",np.hstack([cv2.resize(cuadro(int(t*FPS)),(400,711),interpolation=cv2.INTER_AREA) for t in(0,1.55,3.3,6.05,6.55,7.2)])); cv2.imwrite("k0.png",cuadro(0)); sys.exit()
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 mudo.mp4".split(),stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(cuadro(n)[...,::-1].tobytes())
    p.stdin.close(); p.wait()
