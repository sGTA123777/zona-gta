import cv2,numpy as np,subprocess,sys,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from cortes import L,S
W,H,FPS=1080,1920,30
I="/usr/share/fonts/opentype/inter/Inter-%s.otf"
FT=lambda n,s:ImageFont.truetype(I%n,s)
LU=sorted(glob.glob("luc_*.png"))
LU=LU[LU0:LU1] if (LU0:=4) is not None and (LU1:=37) else LU
nL=len(LU);nJ=len(L);HOLD=54
idx={}
for j,(n,i,t) in enumerate(L): idx.setdefault(n,j)
A_moto=nL;A_vuelo=nL+idx["vuelo"];A_para=nL+idx["para"];A_pie=nL+idx["pie"];A_fin=nL+nJ;N=A_fin+HOLD
CAE=A_vuelo+int((8.60-7.17)*FPS)
ease=lambda p:1-(1-min(max(p,0),1))**3
def back(p):
    p=min(max(p,0),1);c=1.4;return 1+(c+1)*(p-1)**3+c*(p-1)**2
def grade(im,k):
    f=im.astype(np.float32)/255
    if k=="J": f=np.power(f,.80)*np.float32([1.06,1.0,.965])
    else: f=np.power(f,.92)
    g=f.mean(2,keepdims=True);f=g+(f-g)*(1.16 if k=="J" else 1.12)
    f=f+(f-.45)*.06
    b=cv2.GaussianBlur(f,(0,0),1.2);f=f+(f-b)*(.30 if k=="J" else .14)
    return np.clip(f,0,1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VIG=1-.42*np.clip(((xx/W-.5)**2*1.6+(yy/H-.5)**2*2.0),0,1)[...,None]
def zoom(im,z,cx,cy,dx=0,dy=0):
    h,w=im.shape[:2];w2,h2=w/z,h/z;x=min(max(cx*w-w2/2,0),w-w2)+dx;y=min(max(cy*h-h2/2,0),h-h2)+dy
    return cv2.warpAffine(im,np.float32([[W/w2,0,-x*W/w2],[0,H/h2,-y*H/h2]]),(W,H),flags=cv2.INTER_AREA if w2>W else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
_fin=None
def base(n):
    global _fin
    if n<nL:
        im=cv2.imread(LU[n]);h=im.shape[0];w=h*9/16;p=n/nL
        c=float(np.interp(n,[0,nL-1],[LX0,LX1]));x=min(max(c-w/2,0),im.shape[1]-w)
        im=cv2.warpAffine(im,np.float32([[W/w,0,-x*W/w],[0,H/h,0]]),(W,H),flags=cv2.INTER_LANCZOS4)
        return grade(zoom(im,1+.05*p,.5,.35),"L")
    if n<A_fin:
        im=cv2.imread(f"u/{n-nL:04d}.png");k=n-A_vuelo;z=1;dx=dy=0
        if n<A_vuelo: z=1+.05*(n-A_moto)/(A_vuelo-A_moto)
        for a,g in((A_vuelo-2,34),(CAE,30)):
            q=n-a
            if 0<=q<9: am=g*(1-q/9)**2;dx+=am*np.sin(q*2.4);dy+=am*np.cos(q*3.1);z=max(z,1.045)
        out=grade(zoom(im,z,.5,.5,dx,dy) if z!=1 else im,"J")*VIG
        if n in(A_vuelo-1,A_vuelo): out=np.clip(out+(.55 if n==A_vuelo-1 else .28),0,1)
        return np.clip(out,0,1)
    if _fin is None: _fin=cv2.imread("ultimo4x.png")
    p=ease((n-A_fin)/20);q=(n-A_fin)/HOLD
    f=grade(zoom(_fin,1+.66*p+.10*q,.58,.33+.175*p),"J")*VIG
    g=f.mean(2,keepdims=True)*np.float32([1.05,1,.95]);s=.85*ease((n-A_fin)/12);g=np.clip(g,0,1);g=g*.35+.65*(g*g*(3-2*g));return np.clip(f*(1-s)+g*1.04*s,0,1)
LX0,LX1=895,975
# ---- globos
def sombra(im,r=18,a=120):
    s=Image.new("RGBA",(im.width+80,im.height+80),(0,0,0,0));m=Image.new("L",s.size,0);m.paste(im.split()[3].point(lambda v:v*a//255),(40,48));m=m.filter(ImageFilter.GaussianBlur(r))
    s.putalpha(m);s.alpha_composite(im,(40,40));return s
def globo(q,txt=None,dots=None):
    K=3;f=FT("SemiBold",62*K);d=ImageDraw.Draw(Image.new("L",(9,9)))
    tw=d.textlength(txt,font=f) if txt else 118*K
    w,h=int(tw+44*2*K),116*K;im=Image.new("RGBA",(w+26*K,h+8*K),(0,0,0,0));d=ImageDraw.Draw(im)
    col=(255,255,255,255) if q=="L" else (10,132,255,255);ox=26*K if q=="L" else 0
    d.rounded_rectangle((ox,0,ox+w-1,h-1),54*K,fill=col)
    if q=="L": d.polygon([(ox+8*K,h-62*K),(ox-20*K,h+1*K),(ox+62*K,h-6*K)],fill=col)
    else: d.polygon([(w-8*K,h-62*K),(w+20*K,h+1*K),(w-62*K,h-6*K)],fill=col)
    if txt: d.text((ox+w/2,h/2-2*K),txt,font=f,fill=(17,17,20) if q=="L" else "white",anchor="mm")
    else:
        for j in range(3):
            v=.5+.5*np.sin(dots*.55-j*1.0);c=int(200-90*v);r=(12+2.5*v)*K;x=ox+w/2+(j-1)*42*K
            d.ellipse((x-r,h/2-r-4*K*v,x+r,h/2+r-4*K*v),fill=(c,c,c+6))
    return im.resize((im.width//K,im.height//K),Image.LANCZOS)
def avatar():
    im=Image.open(LU[len(LU)//2]).convert("RGB").crop(AV).resize((336,336),Image.LANCZOS);m=Image.new("L",(336,336));ImageDraw.Draw(m).ellipse((0,0,335,335),fill=255)
    b=Image.new("RGBA",(360,360),(0,0,0,0));ImageDraw.Draw(b).ellipse((0,0,359,359),fill="white");b.paste(im,(12,12),m);return b.resize((112,112),Image.LANCZOS)
AV=(900,300,1260,660)
Y1,Y2=412,1130
t_voy=nL-17;t_casi=A_para+8;t_dots=A_pie+4;t_msg=A_fin-1
fade=lambda n,a,b:1-min(max((n-a)/(b-a),0),1)
G={}
def pon(cv,q,y,n,t0,txt=None,al=1.0,dots=None):
    if n<t0 or al<=0:return
    k=(q,txt) if txt else None
    im=G.get(k) if k else None
    if im is None: im=sombra(globo(q,txt,dots));G[k]=im if k else None
    p=back((n-t0+1)/7);z=.55+.45*p
    if z!=1: im=im.resize((max(1,int(im.width*z)),max(1,int(im.height*z))),Image.LANCZOS)
    if al<1: im=im.copy();im.putalpha(im.split()[3].point(lambda v:int(v*al)))
    x=(166-40-26) if q=="L" else W-44-im.width+40-26+26
    yb=y+int((G[k].height if k else im.height/z)*(1-z))-40
    cv.alpha_composite(im,(int(x),int(yb)))
    if q=="L":
        a=AVA if al>=1 else AVA.copy()
        if al<1:a.putalpha(a.split()[3].point(lambda v:int(v*al)))
        cv.alpha_composite(a,(34,y+4))
def comp(n):
    f=(base(n)*255).astype(np.uint8);cv=Image.fromarray(f[:,:,::-1]).convert("RGBA")
    a1=1.0 if n<A_moto else 0
    pon(cv,"L",196,n,-20,"estoy sola",a1);pon(cv,"J",322,n,t_voy,"voy",a1)
    pon(cv,"J",Y1,n,t_casi,"ya casi llego",fade(n,t_msg-8,t_msg-2) if n<t_msg else 0)
    if t_dots<=n<t_msg: pon(cv,"L",Y2,n,t_dots,None,1,n)
    pon(cv,"L",Y2,n,t_msg,"perdón, no era para ti")
    return cv.convert("RGB")
AVA=avatar()
if __name__=="__main__":
    print("cuadros",N,"seg",N/FPS,dict(moto=A_moto,vuelo=A_vuelo,cae=CAE,para=A_para,pie=A_pie,fin=A_fin,voy=t_voy,casi=t_casi,dots=t_dots,msg=t_msg))
    if sys.argv[1:]==["todo"]:
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 mudo.mp4",shell=True,stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(comp(i).tobytes())
        p.stdin.close();p.wait()
    else:
        ks=[int(x) for x in sys.argv[1:]];im=Image.new("RGB",(432*len(ks),768))
        for a,k in enumerate(ks): im.paste(comp(k).resize((432,768),Image.LANCZOS),(432*a,0))
        im.save("k.jpg",quality=90)
