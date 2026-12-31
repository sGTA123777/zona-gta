import subprocess,numpy as np,cv2,sys,os
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
A="src/4Umsx4omK4o.mp4";B="src/UtO2Ft12UBc.mp4";FPS=60
J="Jason fingiendo que se ahoga";L="Lucía fingiendo que se ahoga"
W,Y,P=(255,255,255),(255,226,92),(255,176,214)
def k(t0,step,xs): return [(t0+i*step,x) for i,x in enumerate(xs)]
s1=k(266.5,.5,[1300,1290,1230,1240,1210,1250,1280,1300,1260,1240,1210,1200,1230])
s2=k(296.5,.5,[1340,1390,1345,1260,1150,1080,1040,1020,1040,1010,1090,1115,1120,1120,1130,1170,1200,1235,1240,1210])
s3=[(195,1360),(195.5,1480),(196,1610),(196.5,1590),(197,1530),(197.5,1520)]
s4=k(236.5,.5,[1580,1490,1430,1370,1200,1250,1155,930,890,970,1075])
s5=k(243.5,.5,[1140,1120,1125,1200,1170,1170,1170,1170,1170,1190,1200,1220,1270,1190,1180])
s6=k(360.5,.5,[950,965,853,853,853,1060,1085,985,1030,1060])
# src, in, out, keyframes, top text, [(sub,t0,t1,color)], (y0,h), audio override
O="El salvavidas más falso de GTA 6"
s0=[(294.5,1300),(295,1375),(295.5,1350),(296,1265),(296.5,1340)]
C=[
(A,172.5,174.15,[(172,965),(175,965)],O,[("Vamos a tener que\nfingirlo, bro.",172.55,174.15,Y)],(90,1172),None),
(A,294.1,296.5,s0,J,[("¡Ayuda! ¡Me ahogo!\n¡Que alguien me salve!",294.1,296.5,W)],None,266.02),
(A,268.42,272.62,s1,J,[("Ay, ese feo me está\narruinando la foto",268.45,270.65,P),("¿Hola? ¡Que me estoy\nahogando, pinche gente!",270.7,272.62,W)],None,None),
(A,296.5,300.15,s2,J,[("¡Soy yo, Manny Muscles!\n¡Vengo a salvarte!",296.6,300.15,Y)],None,None),
(A,300.3,306.0,s2,J,[("¡Ay, gracias a Dios!",300.35,301.5,W),("Me habría muerto si no fueras\ntan valiente y tan genial…",301.5,305.0,W),("¿Y tan guapo?",305.05,306.0,Y)],None,None),
(B,194.85,197.45,s3,L,[("¡Que me estoy\nahogando, carajo!",194.9,197.45,W)],None,None),
(B,236.75,239.55,s4,L,[("¡Miren cómo le hago la RCP!",236.8,239.55,Y)],None,None),
(B,239.55,241.45,s4,L,[("Te rompo la pinche nariz.",239.65,241.45,W)],None,None),
(B,243.9,247.2,s5,L,[("¡Esperen! Tras un examen\nvisual muy profesional…",244.1,247.2,Y)],None,None),
(B,247.75,250.6,s5,L,[("…he decidido que ya\nno necesita RCP.",247.8,250.6,Y)],None,None),
(A,360.45,362.35,s6,"El gran final:",[("¡Cuidado con la lancha!",360.55,362.35,W)],None,None),
(A,362.45,364.95,s6,"El gran final:",[("Nah, mira esta marometa, bro.",362.5,364.95,Y)],None,None),
(A,366.75,368.55,"crash","",[],None,None),
(A,369.3,370.8,"crash","",[],None,None),
(A,379.2,380.35,[(379,1120),(379.5,1250),(380,1120),(380.5,1130)],"",[],None,None),
(A,401.95,403.6,[(402,1300),(402.5,1360),(403,1420),(403.5,1440),(404,1330)],"El salvavidas:",[("Ay, mi pierna…",402.05,403.6,Y)],(200,1080),None),
(A,403.6,405.3,[(403.5,1440),(404,1330),(404.5,1355),(405,1440),(405.5,1440)],"El salvavidas:",[("¡Ayúdame, bro!",403.65,405.3,Y)],(200,1080),393.05),
]
FB=next(p for p in ["/home/claude/zona-gta/motor/fuentes/Montserrat-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"] if os.path.exists(p))
def txt(s,size,col,cy,bottom=False):
    im=Image.new("RGBA",(1080,1920));d=ImageDraw.Draw(im);f=ImageFont.truetype(FB,size);ls=s.split("\n");lh=int(size*1.2)
    y=cy-lh*len(ls) if bottom else cy
    for l in ls:
        w=d.textlength(l,font=f);assert w<960,(l,w)
        d.text(((1080-w)/2,y),l,font=f,fill=col+(255,),stroke_width=max(4,size//11),stroke_fill=(0,0,0,255));y+=lh
    a=np.asarray(im).astype(np.float32);return a[...,2::-1].copy(),a[...,3:]/255
def ov(f,T,op=1):
    c,a=T;ys=np.where(a.max((1,2))>0)[0];y0,y1=ys[0],ys[-1]+1
    f[y0:y1]=(f[y0:y1]*(1-a[y0:y1]*op)+c[y0:y1]*a[y0:y1]*op).astype(np.uint8);return f
SY={0:1480,1:640,2:640,3:1500,4:1450,6:1560,7:560,8:640,9:640,10:560,11:560}
K13=cv2.getStructuringElement(cv2.MORPH_RECT,(17,17));K5=np.ones((5,5),np.uint8)
def th(r): m=r.max(2);return cv2.morphologyEx(m,cv2.MORPH_TOPHAT,K13)
R0=1215;RR0=1140;RC0,RC1=448,2110
def limpia(src,ss,n):
    PD=26;ss-=PD/60;n+=2*PD;return _limpia(src,ss,n)[PD:n-PD]
def _limpia(src,ss,n):
    raw=subprocess.run(f"ffmpeg -nostdin -v error -ss {ss} -i {src} -vf fps=60,crop={RC1-RC0}:{1440-RR0}:{RC0}:{RR0} -frames:v {n} -f rawvideo -pix_fmt bgr24 -".split(),capture_output=True).stdout
    Z=np.frombuffer(raw,np.uint8).reshape(-1,1440-RR0,RC1-RC0,3);n=len(Z);o=R0-RR0
    TH=[th(z[o:280]) for z in Z];MK=[]
    for j in range(n):
        F=[TH[j+x] for x in (6,12,18) if j+x<n];H=[TH[j-x] for x in (6,12,18) if j-x>=0]
        c=[np.minimum.reduce([TH[j]]+q) for q in (F,H) if len(q)==3]
        if len(F)>1 and len(H)>1: c.append(np.minimum.reduce([TH[j]]+F[:2]+H[:2]))
        m=(np.maximum.reduce(c)>30).astype(np.uint8);M=np.zeros(Z.shape[1:3],np.uint8);M[o:280]=cv2.dilate(m,K5);MK.append(M)
    MK=[np.maximum.reduce(MK[max(0,j-5):j+6]) for j in range(n)]
    I=[cv2.inpaint(z,m,3,cv2.INPAINT_TELEA) if m.any() else z for z,m in zip(Z,MK)]
    for bl in (21,9):
        G=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in I]
        dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST);h,w=G[0].shape;yy,xx=np.mgrid[:h,:w].astype(np.float32)
        out=[]
        for j in range(n):
            if not MK[j].any(): out.append(Z[j]);continue
            acc=np.zeros((h,w,3),np.float32);ww=np.zeros((h,w),np.float32)
            for d in (4,-4,9,-9,16,-16,24,-24):
                q=j+d
                if not 0<=q<n: continue
                fl=cv2.blur(dis.calc(G[j],G[q],None),(bl,bl));mx,my=xx+fl[...,0],yy+fl[...,1]
                a=cv2.remap(I[q],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
                v=1-cv2.remap(MK[q].astype(np.float32),mx,my,cv2.INTER_LINEAR,borderValue=1)
                v*=((my>=0)&(my<h));W1=(v>.98)*np.float32(np.exp(-abs(d)/8)**1.5)
                acc+=a*W1[...,None];ww+=W1
            base=np.where(ww[...,None]>0,acc/np.maximum(ww,1e-6)[...,None],I[j])
            al=cv2.GaussianBlur(cv2.dilate(MK[j],np.ones((3,3),np.uint8)).astype(np.float32),(3,3),0)[...,None]
            out.append(np.clip(Z[j]*(1-al)+base*al,0,255).astype(np.uint8))
        I=out
    return out
def run(i):
    src,a,b,ks,top,subs,yh,ao=C[i];n=round((b-a)*FPS);out=f"c/{i:02d}.mp4"
    pr=subprocess.Popen(f"ffmpeg -nostdin -v error -ss {a} -i {src} -vf fps=60 -frames:v {n} -f rawvideo -pix_fmt bgr24 -".split(),stdout=subprocess.PIPE)
    pw=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -c:v libx264 -crf 14 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}".split(),stdin=subprocess.PIPE)
    T=txt(top,58,W,230) if top else None;S=[(txt(s,60,c,SY.get(i,1500),True),x,y) for s,x,y,c in subs]
    buf=[];ths=[];R0=1215;last=None
    def rd():
        d=pr.stdout.read(2560*1440*3)
        return np.frombuffer(d,np.uint8).reshape(1440,2560,3).copy() if len(d)==2560*1440*3 else None
    ZL=limpia(src,a,n) if ks!="crash" else None;j=0;fi=-1;last=None
    while j<n:
        if True:
            f=rd()
            if f is None: f=last.copy()
            else:
                fi+=1
                if ZL and fi<len(ZL): f[RR0:1440,RC0:RC1]=ZL[fi]
            last=f
        else: f=last
        f=f.copy();t=a+j/FPS;tv=t+-0.2
        cut=False
        if ks=="crash":
            rows=np.where(np.percentile(f[:,600:2000].max(2),90,axis=1)>14)[0];y0=rows[0];y1=rows[-1]+1
            if y1<1438 or y0>2: y0+=5;y1-=5
            hh=y1-y0
            if hh<1430 and t>367: cx=np.interp(t,[367,367.5,368,368.5,369,369.5,370],[1350,1350,1290,1290,1320,1430,1430])
            else: cx=np.interp(t,[366.5,367,367.5,370,370.5,371],[1090,1050,1050,1270,1200,1160])
        else:
            y0,hh=yh or (0,1440);cx=np.interp(tv,[x for x,_ in ks],[x for _,x in ks])
        if i==4 and 302.85<=t<304.4: y0,hh=330,890;cx=np.interp(tv,[302.5,303,303.5,304,304.5],[1215,1215,1200,1235,1240])
        w=hh*9/16;x=min(max(cx-w/2,452),2560-w)
        M=np.float32([[1080/w,0,-x*1080/w],[0,1920/hh,-y0*1920/hh]])
        o=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
        if src==B or i==0: o=LB[o]
        if T: ov(o,T)
        for s,x0,x1 in S:
            if x0<=t<x1: ov(o,s)
        pw.stdin.write(o.tobytes());j+=1
    pw.stdin.close();pw.wait();pr.stdout.close();pr.wait();print(i,n,flush=True)
v=np.arange(256)/255.;LB=np.clip(255*(v**0.80*1.06),0,255).astype(np.uint8)
if __name__=="__main__":
    os.makedirs("c",exist_ok=True);ids=[int(x) for x in sys.argv[1:]] or range(len(C))
    with ThreadPoolExecutor(2) as ex: list(ex.map(run,ids))
