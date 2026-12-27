import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,D=1080,1920,30,15.4; Y0=340; VH=H-Y0; FU="/home/claude/zona-gta/motor/fonts/"
A,B,M,K="Iy6I9G2WoBo.mp4","cp24LsISZWc.mp4","OUxxIQjLTt0.mp4","o4680kakDL4.mp4"; Q="HOlRTu5Jy9o.mp4"
AM=(255,196,64)
# (entra, archivo, desde, x0, y0, alto recorte, gamma, golpe en, zoom hacia (x,y) 0..1)
T=[(0,A,308.07,446,0,1440,.72,.6,(.72,.45)),(1.32,B,627.72,730,0,1440,.95,None,(.45,.45)),(3.1,A,186.66,560,0,1440,.70,4.8,(.62,.42)),(5.3,A,18.90,640,0,1440,.70,6.75,(.6,.4)),
   (7.2,B,504.94,500,0,1440,.92,8.0,(.7,.42)),(8.35,B,508.75,640,0,1440,.92,9.4,(.72,.45)),(9.8,M,15.15,226,322,712,.86,10.42,(.6,.5)),(10.87,Q,623.6,808,84,1356,.85,None,(.45,.35)),(11.6,Q,634.5,816,84,1356,.85,None,(.5,.5)),(14.0,K,383.62,585,50,960,.97,None,(.45,.42))]
FIN=[t[0] for t in T[1:]]+[D]; ROTA=[4.8,6.75,8.0,9.4,10.42]; CARGA={}
def clip(i):
    if i not in CARGA:
        CARGA.clear(); t,f,a,x,y,h,g,_,_=T[i]; w=int(h*W/VH)//2*2
        r=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",str(a),"-t",str(FIN[i]-t+.15),"-i",f,"-vf",f"crop={w}:{h}:{x}:{y},"+("hqdn3d=2:2:4:4," if f==M else "")+f"fps=30,scale={W}:{VH}:flags=lanczos","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
        CARGA[i]=(np.frombuffer(r,np.uint8).reshape(-1,VH,W,3),np.clip(255*(np.arange(256)/255)**g*1.02,0,255).astype(np.uint8))
    return CARGA[i]
def pre(im): a=np.asarray(im).astype(np.float32); al=a[...,3:]/255; return a[...,:3][...,::-1]*al,1-al
def pega(x,p,cx,cy,op=1.,e=1.,ang=0):
    a,b=p
    if abs(e-1)>.01 or ang:
        h,w=a.shape[:2]; m=cv2.getRotationMatrix2D((w/2,h/2),ang,e); a=cv2.warpAffine(a,m,(w,h)); b=cv2.warpAffine(b,m,(w,h),borderValue=1.)[...,None]
    h,w=a.shape[:2]; X,Y=int(cx-w/2),int(cy-h/2); x0,y0,x1,y1=max(0,X),max(0,Y),min(W,X+w),min(H,Y+h)
    if x1<=x0 or y1<=y0: return
    r=x[y0:y1,x0:x1]; aa=a[y0-Y:y1-Y,x0-X:x1-X]; bb=b[y0-Y:y1-Y,x0-X:x1-X]; x[y0:y1,x0:x1]=np.clip(r*(1-op*(1-bb))+aa*op,0,255).astype(np.uint8)
S=4
def forma(d,ox,oy,k,**f):  # silueta de botella 74x200
    P=[(26,0),(48,0),(48,10),(46,14),(46,58),(52,74),(68,92),(74,108),(74,188),(66,200),(8,200),(0,188),(0,108),(6,92),(22,74),(28,58),(28,14),(26,10)]
    d.polygon([((ox+x)*k,(oy+y)*k) for x,y in P],**f)
def botella(nivel=1.,rota=False):
    w,h=130,250; im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); ox,oy=28,25
    if rota:
        d=ImageDraw.Draw(im); forma(d,ox,oy,S,fill=(255,255,255,16)); m=Image.new("L",im.size,0); forma(ImageDraw.Draw(m),ox,oy,S,fill=255); bo=np.asarray(m.filter(ImageFilter.MaxFilter(9))).astype(int)-np.asarray(m.filter(ImageFilter.MinFilter(9))); a=np.array(im); a[bo>128]=(255,255,255,80); im=Image.fromarray(a)
        d=ImageDraw.Draw(im); d.line([((ox+4)*S,(oy+70)*S),((ox+70)*S,(oy+140)*S)],fill=(236,64,52,235),width=11*S); d.line([((ox+70)*S,(oy+70)*S),((ox+4)*S,(oy+140)*S)],fill=(236,64,52,235),width=11*S)
        return pre(im.resize((w,h),Image.LANCZOS))
    m=Image.new("L",im.size,0); forma(ImageDraw.Draw(m),ox,oy,S,fill=255)
    g=Image.new("RGBA",im.size,(120,62,18,255)); d=ImageDraw.Draw(g); top=oy+40+(1-nivel)*160
    d.rectangle((0,top*S,w*S,h*S),fill=(214,122,24,255)); 
    if nivel<1: d.rectangle((0,0,w*S,top*S),fill=(150,120,84,255))
    d.rectangle((ox*S,(oy+112)*S,(ox+74)*S,(oy+172)*S),fill=(246,238,220,255)); d.rectangle((ox*S,(oy+126)*S,(ox+74)*S,(oy+158)*S),fill=(196,38,34,255)); d.ellipse(((ox+22)*S,(oy+127)*S,(ox+52)*S,(oy+157)*S),fill=(255,206,70,255))
    d.rectangle((ox*S,(oy+30)*S,(ox+74)*S,(oy+42)*S),fill=(196,38,34,255)); d.rectangle((ox*S,oy*S,(ox+74)*S,(oy+11)*S),fill=(238,204,90,255))
    d.rectangle(((ox+9)*S,(oy+98)*S,(ox+16)*S,(oy+182)*S),fill=(255,232,176,255)); d.rectangle(((ox+31)*S,(oy+16)*S,(ox+34)*S,(oy+66)*S),fill=(255,232,176,255))
    im.paste(g,(0,0),m); return pre(im.resize((w,h),Image.LANCZOS))
LL=botella(); RO=botella(rota=True); NI=[botella(v) for v in np.linspace(1,0,12)]
def pistola():
    im=Image.new("RGBA",(420*2,250*2),(0,0,0,0)); d=ImageDraw.Draw(im); c=(232,232,236,255)
    d.rounded_rectangle((180,130,650,230),16,fill=c); d.polygon([(480,220),(620,220),(680,420),(545,420)],fill=c); d.rounded_rectangle((370,215,500,310),30,outline=c,width=18); d.rectangle((200,110,222,135),fill=c); d.rectangle((600,112,640,135),fill=c)
    d.line([(520,150),(520,210)],fill=(90,90,98,255),width=10); d.line([(550,150),(550,210)],fill=(90,90,98,255),width=10); d.line([(580,150),(580,210)],fill=(90,90,98,255),width=10)
    d.ellipse((190,20,650,480),outline=(236,64,52,255),width=34); d.line([(262,92),(578,408)],fill=(236,64,52,255),width=34); return pre(im.resize((420,250),Image.LANCZOS))
PI=pistola(); F=lambda t:ImageFont.truetype(FU+"Poppins-Bold.ttf",t)
def texto(s,tam=74,mx=940):
    pa=s.split("*"); ft=F(tam); tam=int(tam*min(1,mx/ft.getlength("".join(pa)))); ft=F(tam); tw=ft.getlength("".join(pa)); w=int(tw)+90; h=int(tam*1.9); so=Image.new("RGBA",(w,h),(0,0,0,0)); ImageDraw.Draw(so).text((w/2,h/2+5),"".join(pa),font=ft,fill=(0,0,0,210),anchor="mm",stroke_width=7,stroke_fill=(0,0,0,210)); im=so.filter(ImageFilter.GaussianBlur(5)); d=ImageDraw.Draw(im); x=(w-tw)/2
    for i,p in enumerate(pa): d.text((x,h/2),p,font=ft,fill=(AM if i%2 else (255,255,255))+(255,),anchor="lm",stroke_width=6,stroke_fill=(0,0,0,255)); x+=ft.getlength(p)
    return pre(im)
SUBS=[(0,1.3,"Jason no trae pistola…"),(1.34,3.08,"trae un *six de cervezas*"),(3.12,3.88,"Con la primera"),(3.88,5.28,"cayó *la tienda*"),(5.32,5.98,"Con la segunda"),(5.98,7.18,"*la joyería*"),(7.22,8.33,"Con otras dos"),(8.37,9.78,"*el banco* completo"),(9.82,10.85,"Y con la *quinta*"),(10.88,11.6,"¡se robó"),(11.6,12.8,"un *jet militar!*"),(13.08,13.97,"¿Y la última?"),(14.03,15.4,"Esa era *pa' él*")]
ST=[texto(s[2]) for s in SUBS]; BX=[W/2+(i-2.5)*142 for i in range(6)]; BY=214
rg=np.random.default_rng(7); TR=[[(rg.uniform(-1,1),rg.uniform(-1.3,.3),rg.uniform(6,17),rg.uniform(0,6.3),i) for i in range(16)] for _ in range(6)]
FO=np.zeros((Y0,W,3),np.uint8); FO[:]=(np.linspace(0,1,Y0)[:,None,None]*np.array([10,20,34])+np.array([10,12,18])); BASE=np.zeros((H,W,3),np.uint8); BASE[:Y0]=FO
def cuadro(t):
    i=max(j for j,p in enumerate(T) if p[0]<=t+1e-6); f,lut=clip(i); q=t-T[i][0]; g=T[i][7]; fx,fy=T[i][8]; im=f[min(len(f)-1,int(round(q*30)))]
    z=1+.05*q/(FIN[i]-T[i][0]); dx=dy=0
    if g is not None and t>=g: u=t-g; z+=.16*np.exp(-u*5)+.05; k=26*np.exp(-u*9); dx,dy=k*np.sin(u*90),k*np.cos(u*75)
    x=cv2.warpAffine(im,np.float32([[z,0,W*fx*(1-z)+dx],[0,z,VH*fy*(1-z)+dy]]),(W,VH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); am,s1=(0,1.0) if T[i][1]==M else (.35,1.8)
    x=cv2.addWeighted(x,1+am,cv2.GaussianBlur(x,(0,0),s1),-am,0); x=cv2.LUT(x,lut); h=cv2.cvtColor(x,cv2.COLOR_BGR2HSV); h[...,1]=cv2.multiply(h[...,1],1.18); x=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    if g is not None and 0<=t-g<.05: x=cv2.addWeighted(x,.8,np.full_like(x,255),.2,0)
    o=BASE.copy(); o[Y0:]=x; o[Y0-5:Y0]=(64,196,255)
    if 11.6<=t<11.95: o[Y0:]=cv2.warpAffine(o[Y0:].copy(),np.float32([[1.03,0,-W*.015+9*np.sin(t*95)],[0,1.03,-VH*.015+9*np.cos(t*80)]]),(W,VH),borderMode=cv2.BORDER_REPLICATE)
    if t<1.32: pega(o,PI,W/2,BY-6,1,1+.1*np.exp(-t*8)*np.cos(t*30))
    else:
        for b in range(6):
            t0=1.55+b*.15
            if t<t0: continue
            u=t-t0; e=1+.35*np.exp(-u*11)*np.cos(u*28) if u<.6 else 1
            if b<5 and t>=ROTA[b]:
                v=t-ROTA[b]; pega(o,RO,BX[b],BY)
                if v<.55:
                    for a,c,r,an,n in TR[b]:
                        px,py=BX[b]+a*520*v,BY+c*430*v+900*v*v; pt=np.array([[np.cos(an+v*9+2.1*k)*r,np.sin(an+v*9+2.1*k)*r] for k in range(3)])+(px,py); cv2.fillPoly(o,[pt.astype(np.int32)],[(40,140,235),(200,235,255),(24,90,180)][n%3],cv2.LINE_AA)
            elif b==5 and t>=12.95:
                if t<14.0: pega(o,LL,BX[b],BY,1,1.06+.07*np.sin((t-12.95)*13),6*np.sin((t-12.95)*20))
                else: pega(o,NI[min(11,int((t-14.0)/1.2*11.9))],BX[b],BY,1,1.06,-10)
            else: pega(o,LL,BX[b],BY,1,e)
    for (a,b,_),p in zip(SUBS,ST):
        if a<=t<b: v=min(1,(t-a)/.08); pega(o,p,W/2,760 if 11.4<=a<14 else 1405,1,.88+.12*v if v<1 else 1)
    return o
if __name__=="__main__":
    ar=[a for a in sys.argv[1:] if not a.startswith("mg=")]
    if len(ar)>1:
        G=[cv2.resize(cuadro(float(a)),(300,533),interpolation=cv2.INTER_AREA) for a in ar[0].split(",")]
        while len(G)%8: G.append(G[0]*0)
        cv2.imwrite(ar[1],np.vstack([np.hstack(G[i:i+8]) for i in range(0,len(G),8)]))
    else:
        p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","mezcla.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",ar[0]],stdin=subprocess.PIPE)
        for i in range(int(D*FPS)): p.stdin.write(cv2.cvtColor(cuadro(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); p.wait(); print("ok")
