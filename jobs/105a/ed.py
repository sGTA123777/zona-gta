import subprocess,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
F=60;S="src.mp4";H0=1.40  # H0: gancho antes del primer compás
# B = segundos por compás (lo fija la música)
R=lambda m:round((m-76.60)*F)/F   # segundo de la musica -> video
H=[R(x) for x in(77.70,78.60,84.81,85.68,88.33,89.24)];G1,G2,FF,CL=R(81.25),R(82.12),R(90.49),R(93.46)
A=[(479.0,0.0,H[0]-.68,[(478.9,1100),(479.6,1080)],.95),
(20.31,H[0],H[1]-.53,[(19,1080),(21,1080)],.86),
(41.37,H[1],H[1]+.92,[(40,1130),(42.5,1180)],.80),
(170.80,None,H[1]+1.72,[(170.5,1090),(172.6,1150)],.86),
(177.62,None,G1,[(177,1160),(178.4,1100),(179.2,1100)],.86),
(178.95,None,G2+.33,[(178.7,1080),(179.1,1090),(179.6,1190),(180.3,1130)],.78),
(185.95,None,G2+1.23,[(186,1280),(188,1280)],.9),
(188.34,H[2],H[3]-.53,[(187,1180),(189.2,1180)],.9),
(196.12,H[3],H[3]+.82,[(195,1140),(197,1200)],.9),
(278.45,None,H[4]-.58,[(277.5,1090),(278.5,1160),(279.6,1230)],.85),
(308.67,H[4],H[5]-.74,[(307.9,930),(308.6,1000),(309,1040)],.84),
(334.82,H[5],H[5]+.80,[(333.8,1000),(336,1040)],.80),
(352.55,None,H[5]+1.62,[(352,1000),(353.4,1010)],.82),
(444.45,None,H[5]+2.62,[(444,1080),(446,1080)],.9),
(468.62,None,CL,[(467,1180),(467.8,1180),(468.4,1020),(469.5,1110)],.9),
(None,None,19.0,[(475.5,1090),(476.5,1120),(477,1130),(477.6,1080),(478.02,1330),(478.5,1290),(478.8,1150),(479.0,1100)],.95)]
Z={1:(20.31,1230,700),2:(41.37,1325,740),7:(188.34,1245,690),8:(196.12,1290,690),10:(308.67,1285,800),11:(334.82,1335,790),6:(0,1300,730)}
AUD={1:.04,2:.06,7:.13,8:.15,10:.07,11:.09}
C=[];t=0
for i,(s,a,f,k,g) in enumerate(A):
    d=round((f-t)*F)/F
    s0=479.0-d if s is None else (s if a is None or i==0 else s-(a-t))
    C.append((s0,t,d,k,g));t=round(t+d,4)
TOT=t
LOOT=(C[12][1],CL)
CAP=[(["Robó 3 tiendas","con puras cervezas"],0,C[3][1]-.15),
(["Se le acabaron…"],C[3][1],C[4][1]+.1),
(["…fue por otro six"],C[4][1]+.1,C[6][1]),
(["y ya que andaba ahí…"],C[6][1],H[2]-.1),
(["Todavía traía cervezas"],C[9][1],C[10][1]+.35)]
FN="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf";Y0,HH=300,1440
def txt(L):
    im=Image.new("RGBA",(1080,1920));d=ImageDraw.Draw(im);z=84;f=ImageFont.truetype(FN,z)
    y0=88 if len(L)>1 else 165
    if L[0].startswith("El six"): y0=88
    for i,s in enumerate(L):
        w=d.textlength(s,font=f);assert w<1000,(s,w);d.text(((1080-w)/2,y0+i*92),s,font=f,fill=(255,255,255,255),stroke_width=6,stroke_fill=(0,0,0,255))
    a=np.asarray(im).astype(np.float32);return a[...,2::-1],a[...,3:]/255
def cache(v): return txt(['El six: $20',f'El botín: ${v:,}'])
def main(out):
    pw=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r {F} -i - -c:v libx264 -crf 15 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}".split(),stdin=subprocess.PIPE)
    P=[(txt(c),a,b) for c,a,b in CAP]
    for ci,(s0,t0,d,ks,g) in enumerate(C):
        n=round(d*F);pr=subprocess.Popen(f"ffmpeg -nostdin -v error -ss {s0:.4f} -i {S} -vf fps={F} -frames:v {n} -f rawvideo -pix_fmt bgr24 -".split(),stdout=subprocess.PIPE)
        lut=np.clip(255*(np.arange(256)/255.)**g,0,255).astype(np.uint8);tt=[k[0] for k in ks];xx=[k[1] for k in ks];last=None
        for j in range(n):
            b=pr.stdout.read(2560*1440*3)
            if len(b)==2560*1440*3: last=np.frombuffer(b,np.uint8).reshape(1440,2560,3)
            u=np.mean([np.interp(s0+j/F+q,tt,xx) for q in np.linspace(-.2,.2,9)]);x=int(np.clip(u-540,0,1480))
            o=np.zeros((1920,1080,3),np.uint8);
            cx,cy,w=x+540,720,1080
            if ci in Z:
                hz,zx,zy=Z[ci];v=np.clip((s0+j/F-(hz-.34))/.2,0,1);v=v*v*(3-2*v);w=1080-(1080-610)*v;cx+=(zx-cx)*v;cy+=(zy-cy)*v
            hh=w*4/3;cx=np.clip(cx,w/2,2560-w/2);cy=np.clip(cy,hh/2,1440-hh/2);k=1080/w
            q=last[:,x:x+1080] if w==1080 else cv2.warpAffine(last,np.float32([[k,0,-(cx-w/2)*k],[0,k,-(cy-hh/2)*k]]),(1080,1440),flags=cv2.INTER_LANCZOS4)
            o[Y0:Y0+HH]=cv2.LUT(q,lut);t=t0+j/F
            if t>=LOOT[0]:
                v=min(1,(t-LOOT[0])/(LOOT[1]-LOOT[0]));v=round(34182*v**1.6);v=34182 if t>=LOOT[1] else v
                c,al=cache(v);o[60:300]=(o[60:300]*(1-al[60:300])+c[60:300]*al[60:300]).astype(np.uint8)
            for (c,al),a,e in P:
                if a<=t+1e-6<e: o[60:300]=(o[60:300]*(1-al[60:300])+c[60:300]*al[60:300]).astype(np.uint8)
            pw.stdin.write(o.tobytes())
        pr.stdout.close();pr.wait()
    pw.stdin.close();pw.wait()
if __name__=="__main__":
    for c in C: print([round(v,2) for v in c[:3]])
    print("total",round(TOT,2));main(sys.argv[1])
