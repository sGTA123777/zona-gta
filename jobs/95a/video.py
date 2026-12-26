import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,D=1080,1920,30,19.9; FU="/home/claude/zona-gta/motor/fonts/"; S="t.mp4"; SW,SH=2560,1440
ROS,AZU=(255,178,222),(158,214,255)
def carga(a,d,x0,x1,g):
    x0=max(0,int(x0))//2*2; x1=min(SW,int(x1))//2*2
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(d+.1),"-i",S,"-vf",f"crop={x1-x0}:{SH}:{x0}:0,fps=30","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    lut=np.clip(255*(np.arange(256)/255)**g*1.02,0,255).astype(np.uint8); return np.frombuffer(r,np.uint8).reshape(-1,SH,x1-x0,3),x0,lut
class T:  # toma con camara por claves (u,cx,cy,ancho)
    def __init__(s,a,d,K,g,w=W,h=H): s.a,s.d,s.K,s.g,s.w,s.h,s.f=a,d,K,g,w,h,None
    def en(s,q,w=None,h=None):
        w,h=w or s.w,h or s.h
        if s.f is None: s.f,s.x0,s.lut=carga(s.a,s.d,min(c-an/2 for _,c,_,an in s.K)-40,max(c+an/2 for _,c,_,an in s.K)+40,s.g)
        u=np.clip(q/s.d,0,1); K=s.K; v=K[-1][1:]
        for a,b in zip(K,K[1:]):
            if u<=b[0]: k=(u-a[0])/max(1e-6,b[0]-a[0]); k=k*k*(3-2*k); v=[a[i]+(b[i]-a[i])*k for i in (1,2,3)]; break
        cx,cy,an=v; t=q+s.a; cx+=np.sin(t*2.1)*an*.004; cy+=np.sin(t*1.7)*an*.004; im=s.f[min(len(s.f)-1,int(round(q*30)))]; e=w/an; al=h/e; cy=np.clip(cy,al/2,SH-al/2); cx=np.clip(cx-s.x0,an/2,im.shape[1]-an/2)
        x=cv2.warpAffine(im,np.float32([[e,0,w/2-cx*e],[0,e,h/2-cy*e]]),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); x=cv2.addWeighted(x,1.4,cv2.GaussianBlur(x,(0,0),2.0),-.4,0); x=cv2.LUT(x,s.lut)
        z=cv2.cvtColor(x,cv2.COLOR_BGR2HSV); z[...,1]=cv2.multiply(z[...,1],1.25); return cv2.cvtColor(z,cv2.COLOR_HSV2BGR)
P=[(0,T(247.25,1.72,[(0,1140,690,760),(1,1215,690,650)],.58)),
   (1.72,T(225.35,1.28,[(0,905,600,680),(1,890,570,560)],.85)),
   (3.0,T(296.5,1.5,[(0,1045,700,760),(1,1070,690,620)],.58)),
   (4.45,None),
   (13.42,T(342.8,1.18,[(0,1080,730,640),(1,1070,700,540)],.72)),
   (14.6,T(351.35,1.35,[(0,1100,720,470),(.12,1100,720,470),(.32,1470,760,470),(.72,1475,760,450),(1,1290,800,790)],.58)),
   (15.95,T(355.95,3.98,[(0,1230,760,780),(.3,1230,760,780),(.5,1150,760,780),(.68,1200,760,790),(1,1330,790,800)],.64))]
CAT=T(243.4,9.2,[(0,1450,690,600),(.45,1435,650,520),(1,1430,640,470)],.55); JAS=T(298.0,9.2,[(0,1080,690,640),(1,1040,680,560)],.58); NO=T(225.6,.8,[(0,880,560,520),(1,870,540,440)],.82)
def capa(fn,w,h):
    im=Image.new("RGBA",(w,h),(0,0,0,0)); fn(ImageDraw.Draw(im)); return im
def pre(im): a=np.asarray(im).astype(np.float32); al=a[...,3:]/255; return a[...,:3][...,::-1]*al,1-al
F=lambda n,t:ImageFont.truetype(FU+n+".ttf",t)
def texto(s,tam,col=(255,255,255),b=5,mx=860):
    ft=F("Poppins-Bold",tam); tam=int(tam*min(1,mx/ft.getlength(s))); ft=F("Poppins-Bold",tam); w=int(ft.getlength(s))+90; h=int(tam*1.9); so=capa(lambda d:d.text((w/2,h/2),s,font=ft,fill=(0,0,0,235),anchor="mm",stroke_width=b+3,stroke_fill=(0,0,0,235)),w,h).filter(ImageFilter.GaussianBlur(7)); return pre(Image.alpha_composite(so,capa(lambda d:d.text((w/2,h/2),s,font=ft,fill=col+(255,),anchor="mm",stroke_width=b,stroke_fill=(0,0,0,255)),w,h)))
def pega(x,p,cx,cy,op=1.,e=1.):
    a,b=p
    if abs(e-1)>.01: a=cv2.resize(a,None,fx=e,fy=e); b=cv2.resize(b,None,fx=e,fy=e); b=b[...,None] if b.ndim==2 else b
    h,w=a.shape[:2]; X,Y=int(cx-w/2),int(cy-h/2); x0,y0,x1,y1=max(0,X),max(0,Y),min(W,X+w),min(H,Y+h)
    if x1<=x0 or y1<=y0: return
    r=x[y0:y1,x0:x1]; aa=a[y0-Y:y1-Y,x0-X:x1-X]; bb=b[y0-Y:y1-Y,x0-X:x1-X]; x[y0:y1,x0:x1]=np.clip(r*(1-op*(1-bb))+aa*op,0,255).astype(np.uint8)
def tarjeta(ini,tit,sub,col,w=640):   # tarjeta de telefono: contacto o buzon
    h=150; im=Image.new("RGBA",(w+60,h+60),(0,0,0,0)); s=capa(lambda d:d.rounded_rectangle((30,36,30+w,36+h),40,fill=(0,0,0,150)),w+60,h+60).filter(ImageFilter.GaussianBlur(12)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((30,30,30+w,30+h),40,fill=(250,250,252,245)); d.ellipse((56,53,160,157),fill=col+(255,)); d.text((108,105),ini,font=F("Poppins-Bold",56),fill=(255,255,255,255),anchor="mm"); d.text((186,82),tit,font=F("Poppins-Bold",42),fill=(22,22,28,255),anchor="lm"); d.text((186,130),sub,font=F("Poppins-Bold",31),fill=(105,105,115,255),anchor="lm"); im.paste(CARA,(56,53),MASC); d.ellipse((54,51,162,159),outline=(230,92,160,255),width=6); return pre(Image.alpha_composite(s,im))
r=subprocess.run(["ffmpeg","-v","error","-ss","243.5","-i",S,"-frames:v","1","-vf","crop=196:196:1440:518,scale=104:104:flags=lanczos,eq=gamma=1.75:contrast=1.35:brightness=0.08:saturation=1.7","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout; CARA=Image.frombytes("RGB",(104,104),r); MASC=Image.new("L",(416,416),0); ImageDraw.Draw(MASC).ellipse((0,0,415,415),fill=255); MASC=MASC.resize((104,104),Image.LANCZOS)
TC=tarjeta("C","Catalina","Nuevo contacto guardado",(230,92,160)); TL=tarjeta("C","Catalina","Llamando…",(230,92,160)); TB=tarjeta("C","BUZÓN DE VOZ","Catalina no contestó",(230,92,160),700)
def pill(s,col):
    ft=F("Poppins-Bold",38); w=int(ft.getlength(s))+56; return pre(capa(lambda d:(d.rounded_rectangle((0,0,w-1,65),32,fill=(18,18,24,205)),d.text((w/2,34),s,font=ft,fill=col+(255,),anchor="mm")),w,66))
PC,PJ=pill("Catalina",ROS),pill("Jason",AZU)
B=(255,255,255)
SUBS=[(0,1.0,"A Jason por fin",B),(1.0,1.72,"una chica",B),(1.72,2.97,"le dio su número.",B),(3.0,4.05,"Y en cuanto le marca…",B),(4.48,5.5,"—¿Quién habla?",ROS),(5.53,6.88,"—Soy Jason…",AZU),(6.88,7.79,"el del gimnasio.",AZU),(7.85,8.75,"—¿Cuál de todos?",ROS),(8.96,10.35,"—¿Eres el dominicano guapo?",ROS),(10.5,11.05,"—No.",AZU),(11.1,13.02,"—Ay, ya volvió mi cita del baño.",ROS),(13.02,13.4,"¡Bye!",ROS),(13.6,14.57,"Le vuelve a marcar…",B),(14.6,15.9,"con Lucia al lado.",B),(16.13,17.42,"—Hola, habla Catalina.",ROS),(17.44,18.83,"Si me vas a mandar un regalo,",ROS),(18.85,20,"mi número de cuenta es…",ROS)]
ST=[texto(s[2],66,s[3]) for s in SUBS]
def quien(t): return "C" if 4.45<=t<5.5 or 7.8<=t<10.42 or t>=11.08 else "J"
# corte de la pantalla: el que habla crece
CO=[(4.45,1070),(5.45,1070),(5.65,850),(7.78,850),(7.98,1070),(10.4,1070),(10.52,760),(11.05,760),(11.2,1110),(13.6,1110)]
def cuadro(t):
    i=max(j for j,p in enumerate(P) if p[0]<=t+1e-6); t0,tm=P[i]
    for j,p in enumerate(P):
        if p[1] is not None and j<i: p[1].f=None
    if tm is not None: x=tm.en(t-t0).copy(); ys=1400
    else:
        c=int(np.interp(t,[a for a,_ in CO],[b for _,b in CO])); q=t-4.45; x=np.zeros((H,W,3),np.uint8); k=quien(t)
        a=CAT.en(q,W,c); b=(NO.en(t-10.42,W,H-c) if 10.42<=t<11.08 else JAS.en(q,W,H-c))
        if k=="C": b=cv2.convertScaleAbs(b,alpha=.55)
        else: a=cv2.convertScaleAbs(a,alpha=.55)
        x[:c]=a; x[c:]=b; cv2.rectangle(x,(0,c-5),(W,c+5),(250,250,250),-1); pega(x,PC,135,225,1 if k=="C" else .6); pega(x,PJ,112,c+62,1 if k=="J" else .6); ys=c-85 if k=="C" or t>10.4 else c+640
        if 13.32<=t: x=cv2.convertScaleAbs(x,alpha=.35)
    if t<.0: pass
    if .35<=t<3.0: v=min(1,(t-.35)/.16); v=v*v*(3-2*v); pega(x,TC,W/2,300-(1-v)*260,v)
    if 3.0<=t<4.45: pega(x,TL,W/2,300)
    if t>=15.8: v=min(1,(t-15.8)/.14); pega(x,TB,W/2,310-(1-v)*260,v,1.12)
    for (a,b,_,_),p in zip(SUBS,ST):
        if a<=t<b: v=min(1,(t-a)/.08); pega(x,p,W/2,ys,1,.9+.1*v)
    return x
if __name__=="__main__":
    if len(sys.argv)>2:
        G=[cv2.resize(cuadro(float(a)),(270,480),interpolation=cv2.INTER_AREA) for a in sys.argv[1].split(",")]
        while len(G)%8: G.append(G[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(G[i:i+8]) for i in range(0,len(G),8)]))
    else:
        p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","mezcla.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-af","loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
        for i in range(int(D*FPS)): p.stdin.write(cv2.cvtColor(cuadro(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); p.wait(); print("ok")
