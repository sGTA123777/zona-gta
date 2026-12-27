import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from clips import C,D
W,H,FPS=1080,1920,30; Y0=340; VH=H-Y0; FU="/home/claude/zona-gta/motor/fonts/"; AM=(255,196,64)
cap=cv2.VideoCapture("I30.mp4"); TODO=[]
while 1:
    ok,f=cap.read()
    if not ok or len(TODO)>820: break
    TODO.append(f[190:1088].copy())
FIN=[c[0] for c in C[1:]]+[D]; F=lambda t:ImageFont.truetype(FU+"Poppins-Bold.ttf",t)
LUT={g:np.clip(255*(np.arange(256)/255)**g,0,255).astype(np.uint8) for g in {c[4] for c in C}}
def pre(im): a=np.asarray(im).astype(np.float32); al=a[...,3:]/255; return a[...,:3][...,::-1]*al,1-al
def pega(x,p,cx,cy,op=1.,e=1.):
    a,b=p
    if abs(e-1)>.01:
        h,w=a.shape[:2]; m=cv2.getRotationMatrix2D((w/2,h/2),0,e); a=cv2.warpAffine(a,m,(w,h)); b=cv2.warpAffine(b,m,(w,h),borderValue=1.)[...,None]
    h,w=a.shape[:2]; X,Y=int(cx-w/2),int(cy-h/2); x0,y0,x1,y1=max(0,X),max(0,Y),min(W,X+w),min(H,Y+h)
    if x1<=x0 or y1<=y0: return
    r=x[y0:y1,x0:x1]; aa=a[y0-Y:y1-Y,x0-X:x1-X]; bb=b[y0-Y:y1-Y,x0-X:x1-X]; x[y0:y1,x0:x1]=np.clip(r*(1-op*(1-bb))+aa*op,0,255).astype(np.uint8)
def texto(s,tam=76,mx=960,col=AM,bor=6):
    pa=s.split("*"); ft=F(tam); tam=int(tam*min(1,mx/ft.getlength("".join(pa)))); ft=F(tam); tw=ft.getlength("".join(pa)); w=int(tw)+90; h=int(tam*1.9); so=Image.new("RGBA",(w,h),(0,0,0,0)); ImageDraw.Draw(so).text((w/2,h/2+5),"".join(pa),font=ft,fill=(0,0,0,210),anchor="mm",stroke_width=bor+1,stroke_fill=(0,0,0,210)); im=so.filter(ImageFilter.GaussianBlur(5)); d=ImageDraw.Draw(im); x=(w-tw)/2
    for i,p in enumerate(pa): d.text((x,h/2),p,font=ft,fill=(col if i%2 else (255,255,255))+(255,),anchor="lm",stroke_width=bor,stroke_fill=(0,0,0,255)); x+=ft.getlength(p)
    return pre(im)
SUBS=[(0,1.45,"Nunca *le apuntes*"),(1.45,2.9,"a *este señor*"),(2.95,4.12,"Te voltea a ver…"),(4.15,5.3,"y te hace *así*"),(5.52,6.4,"Le *disparas*"),(6.55,7.35,"y *nada*"),(7.45,8.98,"Si lo *pierdes de vista*"),(9.02,10.3,"ya lo tienes *encima*"),(10.35,11.12,"¿El truco?"),(11.2,12.2,"A puro *trancazo*"),(12.2,13.4,"¡*sí cae!*"),(13.42,14.8,"y te deja *$2,000*")]
ST=[texto(s[2]) for s in SUBS]; NOM=texto("EL INMORTAL",62,900,bor=0); CERO=texto("*0 DAÑO*",70,700,(255,255,255)); PLATA=tuple(cv2.copyMakeBorder(q,60,60,160,160,cv2.BORDER_CONSTANT,value=0.) if j==0 else cv2.copyMakeBorder(q,60,60,160,160,cv2.BORDER_CONSTANT,value=1.)[...,None] for j,q in enumerate(texto("*+ $2,000*",120,900,(96,224,120))))
TIROS=[5.38,6.2]; HP=[(0,1.),(10.37,.74),(11.07,.48),(11.63,.24),(13.6,0.)]
BASE=np.zeros((H,W,3),np.uint8); BASE[:Y0]=(np.linspace(0,1,Y0)[:,None,None]*np.array([22,14,34])+np.array([12,8,14]))
def vida(t): return [v for a,v in HP if a<=t+1e-6][-1]
def barra(o,t):
    if t>=14.0: pega(o,PLATA,W/2,205,1,1+.35*np.exp(-(t-14.0)*9)); return
    dx=0; fl=0
    for g in TIROS+[a for a,_ in HP[1:]]:
        if 0<=t-g<.4: dx=int(16*np.exp(-(t-g)*9)*np.sin((t-g)*80)); fl=max(fl,np.exp(-(t-g)*12))
    x0,x1,y0,y1=90+dx,990+dx,212,276; pega(o,NOM,W/2+dx,150)
    v=vida(t); pv=v
    for (a,b),(c,_) in zip(HP,HP[1:]):
        if c<=t<c+.45: pv=v+(b-v)*(1-(t-c)/.45)
    cv2.rectangle(o,(x0-8,y0-8),(x1+8,y1+8),(235,235,240),-1,cv2.LINE_AA); cv2.rectangle(o,(x0,y0),(x1,y1),(26,18,30),-1)
    cv2.rectangle(o,(x0,y0),(int(x0+900*pv),y1),(120,215,255),-1) if pv>v else None
    c=np.array([44,36,214])*(1-fl)+255*fl; cv2.rectangle(o,(x0,y0),(int(x0+900*v),y1),c.tolist(),-1); cv2.rectangle(o,(x0,y0),(int(x0+900*v),y0+18),np.minimum(c+46,255).tolist(),-1) if v else None
    for g in TIROS:
        if .08<=t-g<.8 and not any(g<h<=t-.08 for h in TIROS): pega(o,CERO,W/2,(y0+y1)//2,1,1+.3*np.exp(-(t-g-.08)*12))
def cuadro(t):
    i=max(j for j,c in enumerate(C) if c[0]<=t+1e-6); t0,s,a,b,g=C[i]; q=(t-t0)/(FIN[i]-t0); q=q*q*(3-2*q) if i==1 else q
    im=TODO[min(len(TODO)-1,int(s*30+.01)+int((t-t0)*30+.01))]; cx,cy,h=[u+(v-u)*q for u,v in zip(a,b)]; cy-=190
    if i==10: cx=np.interp(t,[11.9,12.9,13.35,13.8,14.15],[385,370,320,330,414])
    dx=dy=0
    for k in TIROS+[9.0,10.37,11.07,11.63,13.6]:
        if 0<=t-k<.35: e=np.exp(-(t-k)*10); h*=1-.07*e; dx+=7*e*np.sin((t-k)*85); dy+=7*e*np.cos((t-k)*70)
    w=h*W/VH; cx=min(max(cx+dx,w/2+1),720-w/2-1); cy=min(max(cy+dy,h/2+1),898-h/2-1); z=VH/h
    x=cv2.warpAffine(im,np.float32([[z,0,W/2-z*cx],[0,z,VH/2-z*cy]]),(W,VH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    x=cv2.addWeighted(x,1.45,cv2.GaussianBlur(x,(0,0),2.6),-.45,0); x=cv2.LUT(x,LUT[g]); hs=cv2.cvtColor(x,cv2.COLOR_BGR2HSV); hs[...,1]=cv2.multiply(hs[...,1],1.12); x=cv2.cvtColor(hs,cv2.COLOR_HSV2BGR)
    if i<6: x=(x*VIN).astype(np.uint8)
    o=BASE.copy(); o[Y0:]=x; o[Y0-5:Y0]=(60,52,230); barra(o,t)
    for (a_,b_,_),p in zip(SUBS,ST):
        if a_<=t<b_: v=min(1,(t-a_)/.08); pega(o,p,W/2,1440,1,.88+.12*v if v<1 else 1)
    return o
yy,xx=np.mgrid[0:VH,0:W].astype(np.float32); VIN=np.clip(1.08-.62*(((xx-W/2)/W)**2*1.7+((yy-VH*.45)/VH)**2*1.7),.45,1)[...,None]
if __name__=="__main__":
    if len(sys.argv)>2:
        G=[cv2.resize(cuadro(float(a)),(300,533),interpolation=cv2.INTER_AREA) for a in sys.argv[1].split(",")]
        while len(G)%8: G.append(G[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(G[i:i+8]) for i in range(0,len(G),8)]))
    else:
        p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","mezcla.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
        for i in range(int(D*FPS)): p.stdin.write(cv2.cvtColor(cuadro(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); p.wait(); print("ok")
