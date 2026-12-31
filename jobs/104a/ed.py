import subprocess,numpy as np,cv2,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
Z="src/ZZ_xCGV4sYg.mp4";T="/home/claude/s101/src2/T2.mp4";F=60;SR=48000
U=2560/322
CY=[79.54,80.46,88.28,89.42]
C=[
(Z,12.3,14.6,[(12.3,133*U),(14.0,133*U),(14.6,138*U)],(0,1440),[("Ganó la LUCÍA real de GTA 6…",12.2,14.7,105),("pero no la mires a ella.",12.2,14.7,195)]),
(Z,17.02,18.05,[(17.0,76*U),(17.4,68*U),(18.1,68*U)],(0,1440),[("Mira al actor de JASON.",17,18.1)]),
(Z,43.0,44.55,[(43,183*U),(43.6,172*U),(44,170*U),(44.5,181*U)],(0,1440),[("Fue el primero en pararse.",43,44.6)]),
(Z,55.62,57.15,[(55.6,181*U),(57.1,181*U)],(0,1440),[("Y mira su cara.",55.6,57.2)]),
(T,64.9,66.18,[(64,1080),(66.2,1060)],None,[("Igual que en el juego.",64,66.2)]),
(T,66.22,68.1,[(66.2,1420),(68.1,1470)],None,[("Igual que en el juego.",66.2,68.8)]),
(Z,134.75,137.45,[(134.7,150*U),(136,152*U),(136.9,135*U),(137.5,135*U)],(0,1440),[("Y ella, en su discurso:",134.7,137.5)]),
(T,CY[0],CY[1],[(79,1390),(81,1390)],"W",[("Por eso se sienten tan reales.",79,81)]),
(T,CY[2],CY[3],[(88,1350),(90,1350)],"W",[("Por eso se sienten tan reales.",88,90)]),
]
SUB={6:[("“Los amo a todos…",134.8,135.75),("te amo, y…”",135.8,137.45)]}
INS={0:"L",1:"J",2:"J",3:"J"}
def inset(k):
    im=cv2.imread(f"i{k}.png");x,y,w=(870,175,430) if k=="L" else (1420,265,310)
    im=cv2.resize(im[y:y+int(w*1.2),x:x+w],(300,360),interpolation=cv2.INTER_AREA);return cv2.copyMakeBorder(im,7,7,7,7,cv2.BORDER_CONSTANT,value=(255,255,255))
FN="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
def txt(s,size,y,col=(255,255,255)):
    im=Image.new("RGBA",(1080,1920));d=ImageDraw.Draw(im);f=ImageFont.truetype(FN,size);w=d.textlength(s,font=f);assert w<1000,(s,w)
    d.text(((1080-w)/2,y),s,font=f,fill=col+(255,),stroke_width=5,stroke_fill=(0,0,0,255));a=np.asarray(im).astype(np.float32);return a[...,2::-1],a[...,3:]/255
Y0,H=300,1440
v_=np.arange(256)/255.;LUTH=np.clip(255*v_**.72*1.12,0,255).astype(np.uint8)
IN={k:inset(k) for k in 'LJ'}
def main(out="v.mp4"):
    pw=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r {F} -i - -c:v libx264 -crf 15 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}".split(),stdin=subprocess.PIPE)
    for i,(s,a,b,ks,yh,caps) in enumerate(C):
        n=round((b-a)*F);pr=subprocess.Popen(f"ffmpeg -nostdin -v error -ss {a} -i {s} -vf fps={F},scale=2560:1440 -frames:v {n} -f rawvideo -pix_fmt bgr24 -".split(),stdout=subprocess.PIPE)
        P=[(txt(c[0],64,c[3] if len(c)>3 else 165),c[1],c[2]) for c in caps]+[(txt(c,60,1560,(255,226,92)),x,y) for c,x,y in SUB.get(i,[])];last=None
        for j in range(n):
            d=pr.stdout.read(2560*1440*3)
            if len(d)==2560*1440*3: last=np.frombuffer(d,np.uint8).reshape(1440,2560,3)
            f=last;t=a+j/F
            if yh=='W': y0,h=148,1143
            elif yh: y0,h=yh
            else:
                if j==0:
                    r=np.where(np.percentile(f[:,500:2060].max(2),92,axis=1)>18)[0];y0,h=r[0]+4,r[-1]-r[0]-8
                    if h>1300: y0,h=146,1148
                    print(i,y0,h)
            HH=H;YY=Y0
            if yh=='W': HH=round(1143*1080/1180);YY=Y0+(H-HH)//2
            w=h*1080/HH;tt=np.array([k[0] for k in ks]);u=np.interp(t,tt,[k[1] for k in ks])
            # paneo suave
            u=np.mean([np.interp(t+q,tt,[k[1] for k in ks]) for q in np.linspace(-.25,.25,9)])
            x=min(max(u-w/2,0),2560-w);k=1080/w
            o=np.zeros((1920,1080,3),np.uint8)
            o[YY:YY+HH]=cv2.warpAffine(f,np.float32([[k,0,-x*k],[0,k,-y0*k]]),(1080,HH),flags=cv2.INTER_LANCZOS4 if k>1 else cv2.INTER_AREA)
            if i in INS:
                q=IN[INS[i]];hh,ww=q.shape[:2];yy=Y0+H-hh-30;xx=30
                o[yy:yy+hh,xx:xx+ww]=q
            for (c,al),t0,t1 in P:
                if t0<=t<t1:
                    m=al[...,0].any(1);r=np.where(m)[0];p,q=r[0],r[-1]+1;o[p:q]=(o[p:q]*(1-al[p:q])+c[p:q]*al[p:q]).astype(np.uint8)
            pw.stdin.write(o.tobytes())
        pr.stdout.close();pr.wait()
    pw.stdin.close();pw.wait()
def rd(p,a,d): return np.frombuffer(subprocess.run(f"ffmpeg -nostdin -v error -ss {a} -t {d} -i {p} -f f32le -ac 2 -ar {SR} -".split(),capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def audio():
    L=[round((c[2]-c[1])*F)*SR//F for c in C];S=np.cumsum([0]+L);tot=S[-1];o=np.zeros((tot+SR,2))
    def put(p,a,st,en,g,fi=.06,fo=.06):
        st,en=int(max(st,0)),int(min(en,tot));x=rd(p,a,(en-st)/SR);x=x[:en-st];q=int(fi*SR);w=int(fo*SR);e=np.ones(len(x));e[:q]=np.linspace(0,1,q);e[-w:]*=np.linspace(1,0,w);o[st:st+len(x)]+=x*e[:,None]*g
    k=SR
    put(Z,12.3,0,S[4]+.5*k,1.0,.01,.6)
    put(Z,20.0,S[4]-.1*k,S[6]+.1*k,.35,.5,.2)
    put(T,64.9-.15,S[4]-.15*k,S[6]+.1*k,1.9,.2,.15)
    put(Z,134.75-.1,S[6]-.1*k,S[7]+.1*k,1.25,.1,.1)
    put(Z,139.6,S[7]-.1*k,tot,2.6,.15,.12)
    sf.write("mix0.wav",o[:tot],SR);print(tot/SR,[round(x/SR,2) for x in S])
if __name__=="__main__": audio();main()
