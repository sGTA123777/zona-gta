import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,60
VY,VH=470,1440-90   # ventana de video 4:5 (1080x1350)
I="/usr/share/fonts/opentype/inter/Inter-%s.otf"
F=lambda n,s:ImageFont.truetype(I%n,s)
def load(f):
    c=cv2.VideoCapture(f);L=[]
    while True:
        ok,im=c.read()
        if not ok:break
        L.append(cv2.imencode('.jpg',im,[1,97])[1])
    return L,c.get(5)
J,fj=load("jason_raw.mov");M,fm=load("moto_raw.mov")
# (clip, t0, t1, velocidad, [(t,x0)...], y0, alto_recorte)
SEG=[("J",.25,1.35,1,[(.25,502),(.7,509),(.85,515),(1.05,535),(1.2,550),(1.35,558)],0,1080),
 ("M",1.75,2.84,1,[(1.75,545),(2.5,470),(2.84,520)],0,1080),
 ("M",7.17,9.25,1,[(7.17,590),(7.62,500),(8.0,470),(8.5,540),(8.8,600),(9.25,590)],0,1080),
 ("M",9.25,11.27,1.7,[(9.25,590),(11.27,560)],0,1080),
 ("J",2.98,5.30,1,[(2.98,562),(3.2,562),(3.28,550),(3.38,518),(3.48,506),(5.3,504)],0,1080),
 ("J",5.30,6.93,1.7,[(5.3,504),(5.9,502),(6.3,485),(6.9,480)],0,1080),
 ("J",7.32,8.10,1,[(7.32,500),(8.1,500)],0,1080),
 ("Z",8.10,8.10,1,None,0,1080)]
HOLD=.65
T=[];marks=[];t=0
for s in SEG:
    marks.append(round(t,3)); d=HOLD if s[0]=="Z" else (s[2]-s[1])/s[3]; t+=d
TOT=t; N=int(TOT*FPS)
def lerp(k,t):
    return float(np.interp(t,[a for a,_ in k],[b for _,b in k]))
def crop(im,x,y,h,z=1,cx=None,cy=None):
    w=h*W/VH
    if z!=1:
        w2,h2=w/z,h/z; x=np.clip(cx-w2/2,x,x+w-w2);y=np.clip(cy-h2/2,y,y+h-h2);w,h=w2,h2
    A=np.float32([[W/w,0,-x*W/w],[0,VH/h,-y*VH/h]])
    return cv2.warpAffine(im,A,(W,VH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def grade(im,c):
    f=im.astype(np.float32)/255; f=np.power(f,.84 if c=="M" else .86)
    g=f.mean(2,keepdims=True); f=g+(f-g)*1.14
    b=cv2.GaussianBlur(f,(0,0),1.6); f=f+(f-b)*.35
    return (np.clip(f,0,1)*255).astype(np.uint8)
def frame(i):
    t=i/FPS; k=max(j for j,m in enumerate(marks) if t>=m-1e-6); s=SEG[k]; u=t-marks[k]
    if s[0]=="Z":
        p=min(u/.35,1);p=1-(1-p)**3
        return grade(crop(D(J[int(8.10*fj)]),500,7,1066,1+.3*p,930,430),"J")
    q=s[1]+u*s[3]; L,f=(J,fj) if s[0]=="J" else (M,fm)
    z=1
    if s[0]=='M': m0=lerp([(7.12,64),(7.23,54),(7.33,42),(7.48,27),(7.63,14),(7.83,5),(7.95,0)],q) if q>7 else 0
    else: m0=7
    s=(*s[:5],m0,1080-2*m0)
    return grade(crop(D(L[min(int(q*f),len(L)-1)]),lerp(s[4],q),s[5],s[6]),s[0])
# chat
BG=(11,20,26)
tL=0.0; tV=.62; tC=marks[3]+.42; tY=marks[6]+.28
MSG=[(tL,"L","estoy sola"),(tV,"J","voy"),(tC,"J","ya casi llego"),(tY,"J","ya llegué")]
av=Image.open("/home/claude/s100/base.png").convert("RGB").crop((1375,355,1700,680)).resize((200,200),3)
mk=Image.new("L",(400,400));ImageDraw.Draw(mk).ellipse((0,0,399,399),fill=255);mk=mk.resize((92,92),1);av=av.resize((92,92),1)
def bubble(who,txt):
    f=F("Medium",50);fh=F("Regular",27);d0=ImageDraw.Draw(Image.new("L",(9,9)))
    tw=d0.textlength(txt,font=f);w=int(tw+34*2+ (150 if who=="J" else 104));h=90
    S=3;im=Image.new("RGBA",(w*S,h*S),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w*S-1,h*S-1),30*S,fill=(0,92,75) if who=="J" else (32,44,51));im=im.resize((w,h),1);d=ImageDraw.Draw(im)
    d.text((34,h/2-2),txt,font=f,fill="white",anchor="lm")
    d.text((w-(66 if who=="J" else 26),h-20),"10:04",font=fh,fill=(170,190,195),anchor="rs")
    if who=="J":
        for o in(0,11):
            x=w-56+o;y=h-29;d.line([(x,y),(x+7,y+8),(x+21,y-10)],fill=(83,189,235),width=4,joint="curve")
    return im
B=[bubble(m[1],m[2]) for m in MSG]
D=lambda b:cv2.imdecode(b,1)
ease=lambda p:1-(1-min(max(p,0),1))**3
def panel(t):
    im=Image.new("RGB",(W,VY),BG);d=ImageDraw.Draw(im)
    TOP=236;ST=106
    n=sum(t>=m[0] for m in MSG); 
    # desplazamiento: solo caben 2 mensajes
    sc=0
    for j in range(2,4):
        if t>=MSG[j][0]: sc+=ST*ease((t-MSG[j][0])/.18)
    for j in range(n):
        p=1 if j==0 else ease((t-MSG[j][0])/.18); b=B[j]
        y=int(TOP+j*ST-sc)
        if y<130: continue
        b2=b if p>=1 else b.resize((max(1,int(b.width*(.6+.4*p))),max(1,int(b.height*(.6+.4*p)))),1)
        x=40 if MSG[j][1]=="L" else W-40-b2.width
        im.paste(b2,(x,y+b.height-b2.height),b2)
    if .22<=t<tV:   # Jason escribiendo... no se ve en su propio chat
        pass
    d.rectangle((0,0,W,222),fill=(24,34,41)); 
    im.paste(av,(44,118),mk)
    d.text((160,146),"Lucía",font=F("SemiBold",48),fill="white",anchor="lm")
    d.text((160,192),"en línea",font=F("Regular",30),fill=(0,190,140),anchor="lm")
    return im
CR=ImageFont.truetype(I%"Medium",28)
def comp(i):
    t=i/FPS;v=frame(i);out=Image.new("RGB",(W,H),BG)
    out.paste(Image.fromarray(v[:,:,::-1]),(0,VY)); out.paste(panel(t),(0,0))
    d=ImageDraw.Draw(out)
    k=max(j for j,m in enumerate(marks) if t>=m-1e-6)
    if SEG[k][0]!="M": d.text((36,VY+38),"ashhhavn",font=CR,fill="white",anchor="lm",stroke_width=3,stroke_fill=(20,20,20))
    return out
if __name__=="__main__":
    print("total",round(TOT,2),"marcas",marks,"msg",[round(m[0],2) for m in MSG])
    if len(sys.argv)>1 and sys.argv[1]=="k":
        ts=[float(x) for x in sys.argv[2:]];im=Image.new("RGB",(360*len(ts),640))
        for a,x in enumerate(ts): im.paste(comp(min(int(x*FPS),N-1)).resize((360,640),1),(360*a,0))
        im.save("k.jpg",quality=88)
    else:
        p=subprocess.Popen(f"ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p mudo.mp4".replace("-nostdin ",""),shell=True,stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(comp(i).tobytes())
        p.stdin.close();p.wait()
