import cv2,numpy as np,subprocess,json,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30; J=json.load(open("notas.json")); N,BAT,FIN,D=J["N"],J["BAT"],J["FIN"],J["D"]; MITAD=next(x["t"] for x in N if x["comp"]==8)
Q,R="qWzqd0Y-6ik","RjQMruGIfEM"; FU="/home/claude/zona-gta/motor/fonts/"
# archivo, inicio, centro x (0-1), largo
C=dict(E=(Q,309.44,.508,1.5),E2=(R,475.17,.508,1.3),SILLA=(Q,323.92,.525,1.3),GIRO=(R,499.57,.45,1.0),ROJO=(R,603.33,.50,1.0),G=(Q,492.35,.50,1.0),C=(Q,183.17,.50,1.0),D=(R,295.25,.555,1.0),F=(Q,358.70,.523,1.0),VUELA=(Q,358.70,.575,1.0))
CLARO=dict(GIRO=1.45,ROJO=1.35,C=1.1)
# que toma se ve en cada nota (la nota suena igual); la 48 y la 49 comparten la del muelle: vuela y cae
def toma(j):
    n,c=N[j]["n"],N[j]["comp"]
    if j in (48,49): return "VUELA",48
    if n=="E": return {0:"E",1:"E2",2:"SILLA",3:"E",5:"GIRO",6:"ROJO" if j<22 else "SILLA",11:"SILLA",13:"GIRO" if j<45 else "E2"}.get(c,"E"),j
    if n=="F" and c>=12: return "ROJO",j
    return n,j
COL=dict(C=(60,60,255),D=(40,170,255),E=(90,220,70),F=(255,170,60),G=(230,90,220))
def carga(f,t,d,w,h,cx,z=1.,cy=.5):
    cw=min(2560,int(1440*w/h)); ch=min(1440,int(cw*h/w)); cw,ch=int(cw/z)//2*2,int(ch/z)//2*2; x=int(np.clip(cx*2560-cw/2,0,2560-cw)); y=int(np.clip(cy*1440-ch/2,0,1440-ch))
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-t",str(d),"-i",f+".mp4","-vf",f"crop={cw}:{ch}:{x}:{y},scale={w}:{h}:flags=lanczos,fps=30,eq=brightness=0.03:saturation=1.12:contrast=1.04","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,h,w,3)
FULL={k:carga(v[0],v[1],v[3],W,H,v[2]) for k,v in C.items()}
for k,g in CLARO.items(): FULL[k]=np.stack([cv2.convertScaleAbs(f,alpha=g,beta=6) for f in FULL[k]])
TILE={k:carga(C[k][0],C[k][1],.8,540,640,C[k][2],1.2,.40) for k in "EGCD"}; TILE["E2"]=carga(R,475.17,.8,540,640,.508,1.2,.46); TILE["F"]=carga(Q,358.70,.8,1080,640,.53,1.5,.62)
POS=dict(E=(0,0),G=(540,0),C=(0,640),D=(540,640),F=(0,1280))
CAE=carga(Q,807.62,1.45,W,H,.5); AGUA=carga(Q,809.07,.27,W,H,.5); FI=carga(Q,811.27,1.3,1080,1350,.5)
def alarga(f):
    # el WASTED completo: se ve mas ancho y el rojo de arriba y abajo se continua del borde
    s=cv2.GaussianBlur(f[:60].mean(0,keepdims=True).astype(np.float32),(0,0),40); b=cv2.GaussianBlur(f[-60:].mean(0,keepdims=True).astype(np.float32),(0,0),40); Y=285
    x=np.empty((H,W,3),np.float32); x[:Y+60]=s; x[Y+1290:]=b; x[Y+60:Y+1290]=f[60:1290]; k=np.linspace(0,1,120)[:,None,None]
    x[Y+60:Y+180]=s*(1-k)+f[60:180]*k; x[Y+1170:Y+1290]=f[1170:1290]*(1-k)+b*k; return x.clip(0,255).astype(np.uint8)
FINAL=[alarga(f) for f in FI]
def zoom(x,z):
    if z<1.002: return x
    h,w=x.shape[:2]; return cv2.warpAffine(x,np.float32([[z,0,w/2*(1-z)],[0,z,h/2*(1-z)]]),(w,h),flags=cv2.INTER_LINEAR)
# guirnalda de focos: cada nota prende los suyos
ORD="CDEFGGFEDC"
def capa(fn,w=W,h=H):
    im=Image.new("RGBA",(w,h),(0,0,0,0)); fn(ImageDraw.Draw(im)); return im
FX=[(int(54+i*108),int(150+46*np.sin(np.pi*((i%5)+.5)/5))) for i in range(10)]
def cable(d):
    p=[]
    for s in range(2):
        for k in range(41): p.append((s*540+k*13.5,118+50*np.sin(np.pi*k/40)))
    d.line(p,fill=(18,40,22,255),width=7)
    for x,y in FX: d.rounded_rectangle((x-9,y-20,x+9,y+4),4,fill=(30,60,34,255))
def pre(im):
    a=np.asarray(im).astype(np.float32); al=a[...,3:]/255; return a[...,:3][...,::-1]*al,1-al
CAB=pre(capa(cable,W,300))
def foco(col,on):
    im=Image.new("RGBA",(220,240),(0,0,0,0)); d=ImageDraw.Draw(im); c=tuple(col[::-1])
    if on: d.ellipse((40,50,180,190),fill=c+(230,)); im=im.filter(ImageFilter.GaussianBlur(26)); d=ImageDraw.Draw(im)
    k=c if on else tuple(int(v*.42) for v in c); d.ellipse((92,98,128,152),fill=k+(255,)); d.ellipse((99,106,109,124),fill=(255,255,255,235 if on else 90)); return pre(im)
FOC={(n,o):foco(COL[n],o) for n in COL for o in (0,1)}
def pega(x,p,cx,cy,op=1.):
    a,b=p; h,w=a.shape[:2]; X,Y=int(cx-w/2),int(cy-h/2); x0,y0,x1,y1=max(0,X),max(0,Y),min(W,X+w),min(H,Y+h)
    if x1<=x0 or y1<=y0: return
    r=x[y0:y1,x0:x1]; aa=a[y0-Y:y1-Y,x0-X:x1-X]; bb=b[y0-Y:y1-Y,x0-X:x1-X]; x[y0:y1,x0:x1]=np.clip(r*(1-op*(1-bb))+aa*op,0,255).astype(np.uint8)
def texto(s,tam,f="Poppins-Bold.ttf"):
    ft=ImageFont.truetype(FU+f,tam); w=int(ft.getlength(s))+120; so=capa(lambda d:d.text((w/2,tam),s,font=ft,fill=(0,0,0,255),anchor="mm",stroke_width=8,stroke_fill=(0,0,0,255)),w,tam*2).filter(ImageFilter.GaussianBlur(9)); im=Image.alpha_composite(so,capa(lambda d:d.text((w/2,tam),s,font=ft,fill=(255,255,255,255),anchor="mm",stroke_width=5,stroke_fill=(0,0,0,255)),w,tam*2)); return pre(im)
rg=np.random.default_rng(4); NV=[(rg.uniform(0,W),rg.uniform(0,H),rg.uniform(110,300),rg.uniform(2,6),rg.uniform(0,6)) for _ in range(70)]
VX,VY=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)); VIN=(255*(1-.20*np.clip((VX**2+VY**2)-.7,0,1))).astype(np.uint8)[...,None].repeat(3,2)
def cuadro(t):
    act=None; prende=[]
    if t<FIN:
        i=max(j for j,x in enumerate(N) if x["t"]<=t+1e-6); a=N[i]; q=t-a["t"]; n=a["n"]; prende=[n] if q<max(.12,a["d"]*.7) else []
        if not 8<=a["comp"]<=10:
            k,j0=toma(i); f=FULL[k]; q=t-N[j0]["t"]; x=zoom(f[min(len(f)-1,int(round(q*30)))],1+.035*np.exp(-q/.06)).copy()
        else:
            x=np.zeros((H,W,3),np.uint8)
            for k in "EGCDF":
                us=[z for z in N if z["n"]==k and MITAD<=z["t"]<=t+1e-6]; f=TILE["E2" if k=="E" and us and us[-1]["comp"]%2 else k]
                on=k==n; im=f[min(len(f)-1,int(round((t-us[-1]["t"])*30)))] if us else f[0]
                if on: im=zoom(im,1+.06*np.exp(-q/.06))
                else:
                    g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); im=cv2.addWeighted(im,.46,g,.16,0)
                X,Y=POS[k]; h,w=im.shape[:2]; im=im.copy(); cv2.rectangle(im,(5,5),(w-6,h-6),COL[k] if on else (25,25,25),14 if on else 6,cv2.LINE_AA); x[Y:Y+h,X:X+w]=im
    elif t<FIN+1.42: q=t-FIN; x=CAE[min(len(CAE)-1,int(q*30))].copy(); prende=list("CDEFG") if int(q*14)%2 else []
    elif t<FIN+1.70: x=AGUA[min(len(AGUA)-1,int((t-FIN-1.42)*30))].copy()
    else: x=FINAL[min(len(FINAL)-1,int((t-FIN-1.70)*30))].copy()
    x=cv2.multiply(x,VIN,scale=1/255)
    if t<FIN+1.42:
        for X,Y,v,r,fa in NV:
            y=(Y+v*t)%(H+20)-10; cv2.circle(x,(int((X+18*np.sin(t*1.3+fa))*8),int(y*8)),int(r*8),(250,250,250),-1,cv2.LINE_AA,3)
    a,b=CAB; x[:300]=np.clip(x[:300]*b+a,0,255).astype(np.uint8)
    for i,(X,Y) in enumerate(FX): pega(x,FOC[(ORD[i],1 if ORD[i] in prende else 0)],X,Y+0)
    if t<2.28: pega(x,TIT,W/2,365,1 if t<2.0 else (2.28-t)/.28)
    if t>FIN+1.95: pega(x,FEL,W/2,1130,min(1,(t-FIN-1.95)/.12))
    return x
TIT=texto("Jingle Bells, pero a golpes",66); FEL=texto("feliz navidad",78)
if __name__=="__main__":
    if len(sys.argv)>2:
        ts=[float(a) for a in sys.argv[1].split(",")]; F=[cv2.resize(cuadro(a),(270,480),interpolation=cv2.INTER_AREA) for a in ts]
        while len(F)%8: F.append(F[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(F[i:i+8]) for i in range(0,len(F),8)]))
    else:
        p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","mezcla.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-af","loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
        for i in range(int(D*FPS)): p.stdin.write(cv2.cvtColor(cuadro(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); p.wait(); print("ok",D)
