import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,D=1080,1920,30,17.65; FU="/home/claude/zona-gta/motor/fonts/"
# t, fuente, inicio, claves(u, cx, cy, ancho) en pixeles de la fuente, gamma
P=[(0,"b",22.05,[(0,1395,740,460),(1,1410,800,385)],.62),
   (1.1,"b",31.0,[(0,1400,600,530),(.35,1400,600,530),(.52,1440,790,350),(1,1440,790,335)],.66),
   (3.1,"b",34.15,[(0,1390,640,600),(1,1400,640,600)],.68),
   (4.6,"m",9.65,[(0,880,500,560),(1,940,560,440)],.8),
   (6.1,"m",12.5,[(0,985,600,400),(1,985,620,350)],.75),
   (7.5,"m",11.55,[(0,1000,620,330),(1,1000,640,300)],.72),
   (8.32,"m",19.3,[(0,985,560,430),(1,1020,600,330)],.72),
   (8.92,"m",26.95,[(0,670,500,470),(1,660,490,450)],.85),
   (9.55,"m",82.95,[(0,840,460,515),(1,870,455,505)],.85),
   (10.55,"m",90.17,[(0,875,470,525),(1,900,480,500)],.85),
   (11.35,"m",160.25,[(0,930,450,500),(1,930,400,400)],.8),
   (11.95,"y",2.6,[(0,690,440,490),(1,700,430,460)],.78),
   (13.45,"y",9.0,[(0,900,420,430),(1,900,420,400)],.78),
   (14.35,"y",25.1,[(0,860,520,520),(1,890,500,450)],.78),
   (15.35,"y",27.55,[(0,830,520,500),(1,870,510,460)],.78),
   (16.3,"y",30.25,[(0,890,530,495),(.35,900,525,480),(1,1030,500,330)],.78)]
SR=dict(b=(2560,1440),m=(1920,1080),y=(1920,1080)); Q={}
def carga(i):
    t,f,a,K,g=P[i]; d=(P[i+1][0] if i+1<len(P) else D)-t; w,h=SR[f]
    x0=max(0,int(min(c-an/2 for _,c,_,an in K))-30)//2*2; x1=min(w,int(max(c+an/2 for _,c,_,an in K))+30)//2*2; cw=x1-x0
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(d+.15),"-i",f+".mp4","-vf",f"crop={cw}:{h}:{x0}:0,fps=30","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    lut=np.clip(255*(np.arange(256)/255)**g*1.02,0,255).astype(np.uint8); return np.frombuffer(r,np.uint8).reshape(-1,h,cw,3),x0,lut
def suave(u): return u*u*(3-2*u)
def cl(K,u):
    for a,b in zip(K,K[1:]):
        if u<=b[0]: s=suave((u-a[0])/max(1e-6,b[0]-a[0])); return [a[k]+(b[k]-a[k])*s for k in (1,2,3)]
    return K[-1][1:]
def capa(fn,w,h):
    im=Image.new("RGBA",(w,h),(0,0,0,0)); fn(ImageDraw.Draw(im)); return im
def pre(im): a=np.asarray(im).astype(np.float32); al=a[...,3:]/255; return a[...,:3][...,::-1]*al,1-al
def texto(s,tam,col=(255,255,255),b=5,mx=830):
    ft=ImageFont.truetype(FU+"Poppins-Bold.ttf",tam); tam=int(tam*min(1,mx/ft.getlength(s))); ft=ImageFont.truetype(FU+"Poppins-Bold.ttf",tam); w=int(ft.getlength(s))+90; h=int(tam*1.9); so=capa(lambda d:d.text((w/2,h/2),s,font=ft,fill=(0,0,0,235),anchor="mm",stroke_width=b+3,stroke_fill=(0,0,0,235)),w,h).filter(ImageFilter.GaussianBlur(7)); return pre(Image.alpha_composite(so,capa(lambda d:d.text((w/2,h/2),s,font=ft,fill=col+(255,),anchor="mm",stroke_width=b,stroke_fill=(0,0,0,255)),w,h)))
def pega(x,p,cx,cy,op=1.,e=1.):
    a,b=p
    if abs(e-1)>.01: a=cv2.resize(a,None,fx=e,fy=e); b=cv2.resize(b,None,fx=e,fy=e); b=b[...,None] if b.ndim==2 else b
    h,w=a.shape[:2]; X,Y=int(cx-w/2),int(cy-h/2); x0,y0,x1,y1=max(0,X),max(0,Y),min(W,X+w),min(H,Y+h)
    if x1<=x0 or y1<=y0: return
    r=x[y0:y1,x0:x1]; aa=a[y0-Y:y1-Y,x0-X:x1-X]; bb=b[y0-Y:y1-Y,x0-X:x1-X]; x[y0:y1,x0:x1]=np.clip(r*(1-op*(1-bb))+aa*op,0,255).astype(np.uint8)
SUBS=[(0,1.0,"Este señor está asaltando"),(1.0,1.9,"una tienda…"),(1.93,3.05,"con un plátano."),(3.13,4.57,"Y apenas es el tercer lugar."),(4.6,5.2,"Segundo lugar:"),(5.2,6.3,"la cajera que se burla"),(6.3,7.48,"porque tiene vidrio blindado."),(7.5,8.32,"—¿Eres tonto o qué?"),(8.34,9.52,"Y hasta le toma fotos."),(9.57,10.42,"Nomás se le olvidó…"),(10.42,11.33,"que había una puerta."),(12.02,12.85,"¿Y el primero?"),(12.9,13.44,"Lucia."),(13.47,14.35,"El cajero le pidió"),(14.35,15.3,"prestada la pistola."),(15.38,16.27,"Y sí se la prestó."),(16.35,17.65,"—¿Y ahora qué vas a hacer?")]
ST=[texto(s[2],62,(190,228,255) if s[2][0]=="—" else (255,255,255)) for s in SUBS]
TIT=texto("Los 3 asaltos más tontos de GTA 6",56,mx=960)
ORO,PLA,BRO=(255,205,60),(205,214,224),(224,142,78)
LIS=[(1,ORO,15.42,"prestó la pistola"),(2,PLA,10.95,"olvidó la puerta"),(3,BRO,1.98,"usó un plátano")]
NUM={k:texto(f"{k}.",70,c) for k,c,_,_ in LIS}; ETI={k:texto(e,44) for k,_,_,e in LIS}; ACT=[(0,4.55,3),(4.55,11.95,2),(11.95,18.4,1)]
GR=np.interp(np.arange(H),[0,120,560,760],[.40,.40,.55,1]).astype(np.float32); GR=(255*GR).astype(np.uint8)[:,None,None].repeat(W,1).repeat(3,2)
def cuadro(t):
    i=max(j for j,p in enumerate(P) if p[0]<=t+1e-6); 
    if i not in Q: Q.clear(); Q[i]=carga(i)
    fr,x0,lut=Q[i]; t0,f,_,K,g=P[i]; t1=P[i+1][0] if i+1<len(P) else D; u=(t-t0)/(t1-t0); cx,cy,an=cl(K,u); cx+=np.sin(t*2.1)*an*.004; cy+=np.sin(t*1.7+2)*an*.004
    if i==9 and 0<=t-10.66<.25: k=(1-(t-10.66)/.25)*an*.02; cx+=np.sin(t*90)*k; cy+=np.cos(t*77)*k
    im=fr[min(len(fr)-1,int(round((t-t0)*30)))]; h=SR[f][1]
    if f!="b" and 60<960-x0<im.shape[1]-60:
        im=im.copy(); X=960-x0; r=im[500:580,X-40:X+40]; M=np.zeros((80,80),np.uint8); cv2.circle(M,(40,40),7 if f=="m" else 20,255,-1); r[:]=cv2.inpaint(r,M,4,cv2.INPAINT_TELEA)
    e=W/an; al=an*H/W; cy=np.clip(cy,al/2,h-al/2); cx=np.clip(cx-x0,an/2,im.shape[1]-an/2)
    x=cv2.warpAffine(im,np.float32([[e,0,W/2-cx*e],[0,e,H/2-cy*e]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); x=cv2.addWeighted(x,1.45,cv2.GaussianBlur(x,(0,0),2.2),-.45,0); x=cv2.LUT(x,lut)
    hsv=cv2.cvtColor(x,cv2.COLOR_BGR2HSV); hsv[...,1]=cv2.multiply(hsv[...,1],1.18); x=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
    if 8.92<=t<9.55:   # la selfie: marco de foto
        q=cv2.resize(x[300:1500],(900,1000)); x=cv2.convertScaleAbs(cv2.GaussianBlur(x,(0,0),18),alpha=.45); cv2.rectangle(x,(66,476),(1014,1540),(245,245,245),-1); x[500:1500,90:990]=q
        fl=max(0,1-(t-8.92)/.2); x=cv2.addWeighted(x,1-fl,np.full_like(x,255),fl,0) if fl else x
    x=cv2.multiply(x,GR,scale=1/255); x=cv2.multiply(x,GR,scale=1/255) if 4.6<=t<6.1 else x; pega(x,TIT,W/2,215)
    for k,c,ta,_ in LIS:
        y=345+(k-1)*92; on=any(a<=t<b and k==r for a,b,r in ACT); pega(x,NUM[k],92,y,1 if on or t>=ta else .8,1.18 if on else 1)
        if t>=ta: v=min(1,(t-ta)/.12); w=ETI[k][0].shape[1]; pega(x,ETI[k],100+w/2+22,y+2,v,.8+.2*v)
    for (a,b,_),p in zip(SUBS,ST):
        if a<=t<b: v=min(1,(t-a)/.08); pega(x,p,W/2,1400,1,.9+.1*v)
    return x
if __name__=="__main__":
    if len(sys.argv)>2:
        F=[cv2.resize(cuadro(float(a)),(270,480),interpolation=cv2.INTER_AREA) for a in sys.argv[1].split(",")]
        while len(F)%8: F.append(F[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(F[i:i+8]) for i in range(0,len(F),8)]))
    else:
        p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","mezcla.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-af","loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
        for i in range(int(D*FPS)): p.stdin.write(cv2.cvtColor(cuadro(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); p.wait(); print("ok")
