import cv2,numpy as np,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from cortes import L,S,ini,FPS
W,H=1080,1920;NF=len(L);FIN=0;N=NF
I="/usr/share/fonts/opentype/inter/InterDisplay-%s.otf";FT=lambda n,s:ImageFont.truetype(I%n,s)
g1,g2,g3=0,ini[1],ini[4]           # inicio de cada intento
imp=[(int((5.28-4.10)*FPS),40),(ini[1]+int((2.75-1.25)/1.35*FPS),26),(ini[3]+int((13.3-12.75)/1.25*FPS),30),(ini[5],24),(ini[7]+4,18)]
x1,x2=ini[1]-24,ini[4]-26          # sale la X
def back(p):
    p=min(max(p,0),1);c=1.6;return 1+(c+1)*(p-1)**3+c*(p-1)**2
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VIG=1-.32*np.clip(((xx/W-.5)**2*1.6+(yy/H-.5)**2*2.0),0,1)[...,None]
G={"trailer":(.78,1.22,1.10),"grua":(.90,1.02,1.03),"puente":(.86,1.16,1.08)}
def base(n):
    p=f"u/{n:04d}.png";im=cv2.imread(p) if os.path.exists(p) else cv2.resize(cv2.imread(f"f/{n:04d}.png"),(W,H),interpolation=cv2.INTER_CUBIC)
    z=1;dx=dy=0
    for a,g in imp:
        q=n-a
        if 0<=q<10:
            m=g*(1-q/10)**2;dx+=m*np.sin(q*2.4);dy+=m*np.cos(q*3.1);z=1.05
    if z>1: im=cv2.warpAffine(im,np.float32([[z,0,W*(1-z)/2+dx],[0,z,H*(1-z)/2+dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    gm,s,c=G[L[n][1]];f=np.power(im.astype(np.float32)/255,gm);g=f.mean(2,keepdims=True);f=(g+(f-g)*s-.5)*c+.5
    for a in(ini[1],ini[4]):           # destello corto entre intentos
        if n==a:f=f+.35
        elif n==a+1:f=f+.15
    return np.clip(f*VIG,0,1)
def txt(cv,t,f,x,y,al=1,z=1,fill=(255,255,255),anchor="mm",st=9):
    d=ImageDraw.Draw(Image.new("L",(9,9)));b=d.textbbox((0,0),t,font=f,anchor="ls",stroke_width=st)
    w,h=b[2]-b[0]+60,b[3]-b[1]+60;im=Image.new("RGBA",(w,h),(0,0,0,0))
    sh=Image.new("L",(w,h),0);ImageDraw.Draw(sh).text((30-b[0],30-b[1]+8),t,font=f,fill=190,anchor="ls",stroke_width=st);sh=sh.filter(ImageFilter.GaussianBlur(10))
    im.putalpha(sh);ImageDraw.Draw(im).text((30-b[0],30-b[1]),t,font=f,fill=fill+(255,),anchor="ls",stroke_width=st,stroke_fill=(12,12,16,255))
    if z!=1:im=im.resize((max(1,int(w*z)),max(1,int(h*z))),Image.LANCZOS)
    if al<1:im.putalpha(im.split()[3].point(lambda v:int(v*al)))
    cv.alpha_composite(im,(max(0,int(x-im.width/2)),int(y-im.height/2)))
def equis(cv,q,ok=False):
    K=2;R=150;im=Image.new("RGBA",(R*2*K,R*2*K),(0,0,0,0));d=ImageDraw.Draw(im)
    d.ellipse((0,0,2*R*K-1,2*R*K-1),fill=(255,255,255,255));d.ellipse((12*K,12*K,(2*R-12)*K,(2*R-12)*K),fill=(226,33,45,255))
    a,b=88*K,212*K
    for p in((a,a,b,b),(a,b,b,a)): d.line(p,fill="white",width=34*K)
    for c in((a,a),(b,b),(a,b),(b,a)): d.ellipse((c[0]-17*K,c[1]-17*K,c[0]+17*K,c[1]+17*K),fill="white")
    z=1.9-.9*back(q/6);im=im.resize((int(2*R*z),int(2*R*z)),Image.LANCZOS)
    cv.alpha_composite(im,(int(W/2-im.width/2),int(760-im.height/2)))
def comp(n):
    cv=Image.fromarray((base(n)*255).astype(np.uint8)[:,:,::-1]).convert("RGBA")
    f=FT("Black",92)
    if n<34: txt(cv,"¿Se puede parar",FT("Black",96),W/2,300);txt(cv,"el tren?",FT("Black",96),W/2,408)
    else:
        for a,b,t in((34,g2,"1. Tráiler"),(g2,g3,"2. Grúa"),(g3,N-34,"3. Abrir el puente")):
            if a<=n<min(b,a+50): txt(cv,t,FT("Black",88),W/2,330,z=.6+.4*back((n-a+1)/7),al=1-min(max((n-a-42)/8,0),1))
    if n>=N-34: txt(cv,"¿Eso cuenta?",FT("Black",100),W/2,340,z=.6+.4*back((n-N+35)/7))
    for a,b in((x1,g2),(x2,g3)):
        if a<=n<b: equis(cv,n-a+1)
    return cv.convert("RGB")
if __name__=="__main__":
    print("seg",round(N/FPS,2),"ini",ini,"imp",[i for i,_ in imp],x1,x2)
    if sys.argv[1:]==["todo"]:
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 13 -preset veryfast -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -color_primaries bt709 -color_trc bt709 -colorspace bt709 mudo.mp4",shell=True,stdin=subprocess.PIPE)
        for i in range(N):p.stdin.write(comp(i).tobytes())
        p.stdin.close();p.wait()
    else:
        ks=[int(x) for x in sys.argv[1:]];im=Image.new("RGB",(324*len(ks),576))
        for a,k in enumerate(ks):im.paste(comp(k).resize((324,576),Image.LANCZOS),(324*a,0))
        im.save("k.jpg",quality=90)
