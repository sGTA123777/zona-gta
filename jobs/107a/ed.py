import subprocess,sys,json,numpy as np,cv2,re,unicodedata
from PIL import Image,ImageDraw,ImageFont
F=30;J="/home/claude/ref5/FB3ZfGIIMrM.mp4";T1="src/T1.mp4";T2="src/T2.mp4";W,H=1080,1920
G="/usr/share/fonts/truetype/google-fonts/Poppins-"
V=sys.argv[2] if len(sys.argv)>2 else "vo_Orus"
WD=[(t,unicodedata.normalize("NFD",w.lower()).encode("ascii","ignore").decode()) for t,w in json.load(open(V+".json"))]
_p=[0]
def q(pat):
    for i in range(_p[0],len(WD)):
        if re.match(pat,WD[i][1]):_p[0]=i+1;return WD[i][0]
    raise SystemExit("no "+pat)
C={}
for k,p in dict(este="este",vio="vio",gta="gta",cuatro="cuatro",antes="antes",ya="ya",arr="arrest",por="por",la="la",quito="quito",comp="comput",proh="(le|prohib)",inter="inter",dejo="^y",enun="en",pero="pero",hab="habitacion",habia="habia",tv="telev",le="le",fire="fire",tecl="tecl",raton="raton",entro="^y",rock="rock",se="se",nov="(90|nov)",gta2="gta",yles="^y",h24="(24|vein)",para="para",lo="lo",enese="en",ylo="^y",sin="sin",c2="cuatro",desp="desp",gta3="gta",porfin="por",alaventa="a$",y4="^y",mas="mas",salio="salio").items():C[k]=q(p)
VEND=WD[-1][0]+.45;TOT=round((VEND+.75)*F)/F
def rd(v,a,d,rate=1.,vf=""):
    """lee d segundos de salida a velocidad rate; devuelve generador de cuadros BGR 2560x1440"""
    n=round(d*F);p=subprocess.Popen(f"ffmpeg -nostdin -v error -ss {a:.3f} -i {v} -t {d*rate+.2:.3f} -vf setpts=PTS/{rate},fps={F}{vf} -frames:v {n} -f rawvideo -pix_fmt bgr24 -".split(),stdout=subprocess.PIPE);last=None
    for _ in range(n):
        r=p.stdout.read(2560*1440*3)
        if len(r)==2560*1440*3:last=np.frombuffer(r,np.uint8).reshape(1440,2560,3)
        yield last.copy()
    p.stdout.close();p.wait()
def crop(f,cx,top,h):
    s=H/h;w=W/s;cx=min(max(cx,w/2),2560-w/2);return cv2.warpAffine(f,np.float32([[s,0,-(cx-w/2)*s],[0,s,-top*s]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def grade(x,g=1.,sat=1.,tint=(1,1,1),sh=.5):
    y=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)[...,None].astype(np.float32);x=y+(x-y)*sat;x=255*(np.clip(x,0,255)/255)**g*np.float32(tint)
    x=np.clip(x,0,255).astype(np.uint8)
    if sh:x=cv2.addWeighted(x,1+sh,cv2.GaussianBlur(x,(0,0),2.2),-sh,0)
    return x
E=lambda x:float(np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)))
def font(b,s):return ImageFont.truetype(G+b+".ttf",s)
# ---------- escenas: cada una genera cuadros 1080x1920 ----------
def gancho(d):
    n=round(d*F);tv=rd(T1,77.25,d,min(.9,1.1/d));m=np.zeros((1440,2560),np.float32)
    cv2.fillPoly(m,[np.int32([(0,6),(1181,4),(1186,675),(0,675)])],1);m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
    for i,b in enumerate(rd(J,49.05,d,.5)):
        c=cv2.resize(next(tv),(1200,675));sh=345;lay=np.zeros_like(b);lay[0:675,sh-14:1200]=c[:,:1214-sh]   # en la tele: GTA 6
        glow=cv2.resize(cv2.GaussianBlur(cv2.resize(lay,(320,180)),(0,0),22),(2560,1440)).astype(np.float32)
        o=np.clip(b*(1-m)*1.3+glow*(1-m)*.5+lay*m*1.05,0,255).astype(np.uint8)
        k=E(i/n);yield grade(crop(o,1100-95*k,0,1318-250*k),.78,1.08)
def cara(d):
    n=round(d*F);rng=np.random.default_rng(2);l=.9
    for i,b in enumerate(rd(J,45.05,d)):
        if i%3==0:l=rng.uniform(.75,1.15)
        yy,xx=np.mgrid[0:1440:8,0:2560:8].astype(np.float32);g=np.exp(-((xx-1620)/420)**2-((yy-560)/480)**2);g=cv2.resize(g,(2560,1440))[...,None]
        o=np.clip(b*(.95+g*l*1.25*np.float32((.72,.95,1.22)))+g*l*9*np.float32((.5,.8,1.2)),0,255).astype(np.uint8)   # luz cálida del tráiler en la cara
        yield grade(crop(o,1655,190+20*i/n,960-70*E(i/n)),.80,1.1)
def perfil(d):
    n=round(d*F)
    for i,b in enumerate(rd(J,17.5,d,.9)):yield grade(crop(b,1215+40*i/n,10+30*i/n,1300-90*i/n),.74,1.1)
def policia(d):
    n=round(d*F)
    for i,b in enumerate(rd(T2,107.80,d,min(1,1.44/d))):yield grade(crop(b,1160+ 60*i/n,146,1146-40*i/n),.78,1.1)
def compu(d,toff):
    n=round(d*F);off=round(toff*F);b=next(rd(J,55.2,.04));m=np.zeros((1440,2560),np.float32);cv2.fillPoly(m,[PC],1);m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
    for i in range(n):
        o=b
        if i>=off:k=min(1,(i-off+1)/3);o=(b*(1-m*k)*(1-.30*k)+m*k*np.float32((16,12,10))).astype(np.uint8)
        yield grade(crop(o,1690,60+40*i/n,1000-110*i/n),.68,1.1)
def triste(d):
    n=round(d*F)
    for i,b in enumerate(rd(J,102.3,d)):yield grade(crop(b,1480,0,1270-110*i/n),.72,1.0,(1.08,1,.94))
def motel(d,pol=False):
    b=next(rd(T2,114.2,.04));n=round(d*F);rng=np.random.default_rng(3)
    for i in range(n):
        h=(1060-130*E(i/n)) if not pol else 900-60*i/n
        x=crop(b,2018,150,h);x=grade(x,.80,1.15)
        if not pol and i in(4,5,9):x=(x*.72).astype(np.uint8)
        if pol:
            a=(i//5)%2;t=np.float32((1.2,.72,.66) if a else (.60,.62,1.28));x=np.clip(x*t*.95,0,255).astype(np.uint8)
        yield x
PC=np.int32([(1630,415),(1832,415),(1830,565),(1631,565)])
CW,CH=1706,960   # lienzo de la tele
def ic(d,k,x,y,c):
    if k=="fire":d.rounded_rectangle([x-120,y-42,x+52,y+42],20,fill=c);d.rectangle([x+62,y-26,x+116,y+26],outline=c,width=11)
    if k=="tecl":
        d.rounded_rectangle([x-165,y-72,x+165,y+72],22,outline=c,width=12)
        for r in(-38,-4):[d.rectangle([x-132+u*48,y+r,x-108+u*48,y+r+20],fill=c) for u in range(6)]
        d.rectangle([x-80,y+32,x+80,y+46],fill=c)
    if k=="raton":d.rounded_rectangle([x-56,y-90,x+56,y+90],56,outline=c,width=12);d.line([x,y-58,x,y-18],fill=c,width=12)
def pant(t):
    """pantalla de la tele en el segundo t"""
    if t<C["fire"]-.12:
        r=np.random.default_rng(int(t*F));g=r.integers(30,215,(CH//5+1,CW//5+1),dtype=np.uint8);g=cv2.resize(g,(CW,CH),interpolation=cv2.INTER_LINEAR);b=(np.sin(np.arange(CH)/70.-t*16)*.18+.82)[:,None];return (g[...,None]*b[...,None]*np.float32((1.0,.95,.9))).astype(np.uint8)
    yy=np.linspace(1,.72,CH)[:,None,None];im=Image.fromarray((np.ones((CH,CW,3))*yy*np.float32((24,44,92))).astype(np.uint8));d=ImageDraw.Draw(im)
    for k,t0,x,n in(("fire",C["fire"],330,"Fire Stick"),("tecl",C["tecl"],853,"Teclado"),("raton",C["raton"],1376,"Ratón")):
        if t<t0:continue
        e=E((t-t0)/.12);c=tuple(int(u+(245-u)*e) for u in(24,44,92));d.rounded_rectangle([x-235,215,x+235,735],34,outline=tuple(int(u+(v-u)*e) for u,v in zip((24,44,92),(92,214,140))),width=9);ic(d,k,x,410,c);d.text((x,620),n,font=font("Bold",84),fill=c,anchor="mm")
    return np.asarray(im)[...,::-1].copy()
def tele(d,t0):
    """una sola toma: el cuarto, la tele apagada, se enciende y la cámara entra en ella"""
    n=round(d*F);Q=np.float32([(1021,336),(1881,312),(1874,799),(1027,803)]);logo=next(rd(T2,4.0,.04))[420:1020,747:1813]
    logo=cv2.resize(logo,(CW,CH),interpolation=cv2.INTER_CUBIC);q0=.075;lg=cv2.resize(logo[int(CH*q0):int(CH*(1-q0)),int(CW*q0):int(CW*(1-q0))],(CW,CH),interpolation=cv2.INTER_CUBIC)
    tp0=C["entro"]-.05;tp1=C["rock"]+.02;src=np.float32([(0,0),(CW,0),(CW,CH),(0,CH)]);bot=np.zeros((1440,2560),np.float32)
    cv2.fillPoly(bot,[np.int32([(1100,744),(1170,744),(1176,830),(1092,830)]),np.int32([(1672,795),(1770,795),(1770,840),(1670,840)])],1);bot=cv2.GaussianBlur(bot,(0,0),1.2)[...,None]
    base=[f for f in rd(T2,129.42,3.6)]
    for i in range(n):
        t=t0+i/F;b=base[min(i,len(base)-1)];sc=pant(t)
        if t>=C["rock"]-.02:
            e=E((t-C["rock"])/.12);sc=cv2.addWeighted(lg,e,sc,1-e,0)
        Hs=cv2.getPerspectiveTransform(src,Q);lay=cv2.warpPerspective(sc,Hs,(2560,1440),flags=cv2.INTER_AREA);mm=cv2.warpPerspective(np.full((CH,CW),1,np.float32),Hs,(2560,1440));mm=cv2.GaussianBlur(mm,(0,0),1.1)[...,None]
        on=.8+.2*np.sin(t*31) if t<C["fire"]-.12 else 1.;room=b.astype(np.float32)*np.float32((.86,.72,.66))*.80
        room=255*(room/255)**1.05;room=room*(1-mm)+np.where(mm>0,lay,0)*mm
        room=room*(1-bot*(on<2))+b*np.float32((.86,.72,.66))*.7*bot
        if on>0:
            g=cv2.GaussianBlur(cv2.resize((lay*(mm)).astype(np.uint8),(320,180)),(0,0),16);room+=cv2.resize(g,(2560,1440)).astype(np.float32)*(1-mm)*1.7*on
        room=np.clip(room,0,255).astype(np.uint8)
        room=room[147:1293];rf=cv2.copyMakeBorder(room,500,500,0,0,cv2.BORDER_REFLECT);bl=cv2.resize(cv2.GaussianBlur(cv2.resize(rf,(640,536)),(0,0),9),(2560,2146));ys=np.arange(2146,dtype=np.float32);fo=np.clip((np.minimum(ys-500,1646-ys))/40+1,0,1)[:,None,None];dk=np.clip(1-np.maximum(500-ys,ys-1646)/300,0,1)[:,None,None];room=((rf*fo+bl*(1-fo))*dk).astype(np.uint8)
        k=E((t-tp0)/(tp1-tp0));s0=i/n*40
        # de la toma del cuarto (A) a la tele de frente (B)
        ha=1560-s0*2.6;wa=ha*9/16;cxa=1462
        y0=-90+s0*1.1;A=np.float32([(cxa-wa/2,y0),(cxa+wa/2,y0),(cxa+wa/2,y0+ha),(cxa-wa/2,y0+ha)])
        bw=CH*9/16*.98;BB=np.float32([[(CW/2-bw/2,6),(CW/2+bw/2,6),(CW/2+bw/2,CH-6),(CW/2-bw/2,CH-6)]]);B=cv2.perspectiveTransform(BB,Hs)[0]
        P=A*(1-k)+B*k;D=np.float32([(0,0),(W,0),(W,H),(0,H)]);HH=cv2.getPerspectiveTransform(P,D)
        o=cv2.warpPerspective(room,HH@np.float64([[1,0,0],[0,1,147-500],[0,0,1]]),(W,H),flags=cv2.INTER_CUBIC)
        if k>.25:   # la pantalla se dibuja directo, nítida
            sm=cv2.warpPerspective(sc,HH@Hs,(W,H),flags=cv2.INTER_CUBIC);mk=cv2.warpPerspective(np.full((CH,CW),1,np.float32),HH@Hs,(W,H))[...,None];a=E((k-.25)/.3);o=(o*(1-mk*a)+sm*mk*a).astype(np.uint8)
        yield o
MALO=[("T1",0,3),("T1",15,18),("T1",24.5,27),("T1",28.5,30),("T1",36.5,40),("T1",41,42),("T1",44,48.5),("T1",50,60),("T1",64,65.9),("T1",67,69),("T1",73,77),("T1",78,91),("T2",0,6),("T2",68.5,75),("T2",77,80),("T2",93.5,96),("T2",97.5,102),("T2",113,114),("T2",122.5,125.9),("T2",127,129.4),("T2",145.5,147),("T2",155.5,170)]
def muro(d,t0,nums):
    """90 pedacitos de los tráileres oficiales; 9 x 10"""
    cw,ch=240,384;clips=[]
    for nm,v,dur,vf in(("T1",T1,90,"crop=900:1440"),("T2",T2,156,"crop=716:1146:922:147")):
        r=subprocess.run(f"ffmpeg -v error -i {v} -t {dur} -vf fps=12,{vf},scale={cw}:{ch}:flags=area -f rawvideo -pix_fmt bgr24 -".split(),capture_output=True).stdout
        fr=np.frombuffer(r,np.uint8).reshape(-1,ch,cw,3);L=14
        for a in np.arange(3,dur-1.3,1.28):
            if any(n==nm and x-1.1<a<y for n,x,y in MALO):continue
            k=int(a*12)
            if k+L<=len(fr) and fr[k:k+L].mean()>28:clips.append(fr[k:k+L].copy())
        del fr,r
    print("recortes distintos",len(clips));rng=np.random.default_rng(11);rng.shuffle(clips);assert len(clips)>=90
    clips=sorted(clips[:90],key=lambda c:0);star=max(range(90),key=lambda i:clips[i].std());clips[star],clips[40]=clips[40],clips[star]
    n=round(d*F);tz=C["h24"]-t0;fn=font("Bold",176)
    for i in range(n):
        t=i/F;cv=np.zeros((ch*10,cw*9,3),np.uint8);fi=int(t*12)%26;fi=fi if fi<14 else 27-fi
        for j,c in enumerate(clips):y,x=divmod(j,9);cv[y*ch+3:(y+1)*ch-3,x*cw+3:(x+1)*cw-3]=c[min(fi,13)][3:-3,3:-3]
        z=E(t/max(.5,C["gta2"]+.25-C["se"]));s=3.2*(1-z)**1.6+.5      # de unos pocos a los 90
        cx,cy=(4.5*cw,4.5*ch);px=cx*(1-z)+cw*4.5*z;py=cy*(1-z)+ch*5*z
        o=cv2.warpAffine(cv,np.float32([[s,0,540-px*s],[0,s,960-py*s]]),(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);o=grade(o,1.0,1.1,sh=.25);o=(o*(1-.55*np.exp(-((np.arange(H)-1497)/120.)**2))[:,None,None]).astype(np.uint8)
        if t>=tz-.05:
            k=E((t-tz+.05)/.15);o=(o*(1-.74*k)).astype(np.uint8);u=max(0,(t-tz-.25)/(d-tz-.25))**1.7;sec=int(86400*(1-min(1,u)))
            tx=f"{sec//3600:02d}:{sec//60%60:02d}:{sec%60:02d}";im=Image.fromarray(o[...,::-1]);dr=ImageDraw.Draw(im);x=540-(6*112+2*52)/2
            for c in tx:
                w=52 if c==":" else 112;dr.text((x+w/2,860),c,font=fn,fill=(255,255,255) if u<.72 else (255,70,60),anchor="mm");x+=w
            o=np.asarray(im)[...,::-1].copy()
        yield o
def redada(d):
    n=round(d*F)
    for i,b in enumerate(rd(T1,48.63,d,min(1,.42/d))):yield grade(crop(b,1480+40*i/n,178,1255-90*i/n),1.15,1.1)
def torre(d):
    n=round(d*F)
    for i,b in enumerate(rd(T2,50.1,d)):yield grade(crop(b,1560,146,1146),1.15,.75,(1.05,.97,.92))
def reja(d):
    n=round(d*F)
    for i,b in enumerate(rd(T1,5.03,d,min(1,1.45/d))):yield grade(crop(b,1400,60,1380-260*E(i/n)),1.12,.8)
def neon(d):
    for b in rd(T1,32.62,d):yield grade(crop(b,1420,0,1440),.9,1.1)
def ciudad(d):
    n=round(d*F)
    for i,b in enumerate(rd(T2,153.2,d)):yield grade(crop(b,1650+80*i/n,146,1146),.85,1.1)
def logo6(d):
    n=round(d*F)
    for i,b in enumerate(rd(T2,159.55,d,1.1)):yield crop(b,1212,-480+60*i/n,2420-130*i/n)
def puerta(d):
    n=round(d*F)
    for i,b in enumerate(rd(T2,60.95,d,min(1,1.45/d))):yield grade(crop(b,860-20*i/n,146,1146-120*i/n),1.25,.95)
def sale(d):
    import os
    n=round(d*F);bg=list(rd(T2,62.28,d,.12));fs=list(rd(J,85.35,d,.42));fn=f"/tmp/saleB_{n}.npy"
    if not os.path.exists(fn):
        from rembg import new_session,remove;se=new_session("isnet-general-use",providers=["CPUExecutionProvider"]);np.save(fn,np.stack([np.asarray(remove(Image.fromarray(f[0:1330,1440:2200,::-1]),session=se,only_mask=True)) for f in fs]))
    M=np.load(fn).astype(np.float32)/255
    for i in range(n):
        b=cv2.GaussianBlur(grade(crop(bg[i],872-8*i/n,146,1146-40*i/n),.95,1.0,sh=0),(0,0),3.2).astype(np.float32)
        f=fs[i][0:1330,1440:2200].astype(np.float32);a=cv2.GaussianBlur(cv2.erode(M[i],np.ones((3,3))),(0,0),1.0)
        g=cv2.cvtColor(f.astype(np.uint8),cv2.COLOR_BGR2GRAY)[...,None].astype(np.float32);f=255*(np.clip(g+(f-g)*1.05,0,255)/255)**.80;xx=np.linspace(1.18,.72,f.shape[1])[None,:,None];f=np.clip(f*xx*np.float32((.70,.90,1.12)),0,255)
        k=1.50+.06*i/n;A=np.float32([[k,0,545-385*k],[0,k,1990-1330*k]]);L=cv2.warpAffine(f,A,(W,H),flags=cv2.INTER_CUBIC);m=cv2.warpAffine(a,A,(W,H))[...,None]
        yield np.clip(b*(1-m)+L*m,0,255).astype(np.uint8)
S=[(0,cara,{}),(C["vio"]-.06,gancho,{}),(C["cuatro"]-.08,perfil,{}),(C["ya"]-.06,policia,{}),(C["la"]-.06,compu,"c"),(C["proh"]-.05,triste,{}),(C["dejo"]-.04,motel,{}),(C["pero"]-.06,tele,"t"),(C["se"]-.05,muro,"m"),(C["lo"]-.06,redada,{}),(C["enese"]+.10,motel,"p"),(C["ylo"]-.04,torre,{}),(C["sin"]-.06,reja,{}),(C["c2"]-.06,neon,{}),(C["gta3"]-.35,ciudad,{}),(C["gta3"]+.42,logo6,{}),(C["y4"]-.06,puerta,{}),(C["salio"]-.04,sale,{}),(TOT,None,{})]
CUT=[round(x[0]*F)/F for x in S]
# ---------- subtítulos ----------
SUB=[("Este chico vio GTA 6","este"),("cuatro años antes que tú","cuatro"),("Ya lo habían arrestado","ya"),("por hackear","por"),("La policía le quitó","la"),("la computadora","comp"),("le prohibió usar internet","proh"),("y lo dejó en un hotel","dejo"),("Pero en la habitación","pero"),("había un televisor","habia"),("Le conectó","le"),("un Fire Stick","fire"),("un teclado","tecl"),("y un ratón","raton"),("y entró a Rockstar","entro"),("Se llevó 90 videos","se"),("de GTA 6","gta2"),("y les dio","yles"),("24 horas","h24"),("para responder","para"),("Lo atraparon","lo"),("en ese mismo hotel","enese"),("y lo encerraron","ylo"),("sin fecha de salida","sin"),("Cuatro años después","c2"),("GTA 6 por fin","gta3"),("salió a la venta","alaventa"),("Y cuatro días más tarde…","y4"),("salió él","salio")]
def sub(tx):
    f=font("Bold",88 if len(tx)<19 else 76 if len(tx)<23 else 70);im=Image.new("RGBA",(W,190),(0,0,0,0));d=ImageDraw.Draw(im);assert d.textlength(tx,font=f)<1010,tx
    sh=Image.new("RGBA",im.size,(0,0,0,0));ImageDraw.Draw(sh).text((540,98),tx,font=f,fill=(0,0,0,210),anchor="mm",stroke_width=8,stroke_fill=(0,0,0,210))
    a=cv2.GaussianBlur(np.asarray(sh),(0,0),5);b=Image.new("RGBA",im.size);b.paste(Image.fromarray(a));ImageDraw.Draw(b).text((540,98),tx,font=f,fill=(255,255,255,255),anchor="mm",stroke_width=5,stroke_fill=(10,10,12,255));return np.asarray(b).astype(np.float32)
def main(out,only=None):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);f=font('Medium',40);w=d.textlength('CASO REAL',font=f);d.rounded_rectangle([540-w/2-30,1318,540+w/2+30,1388],12,fill=(10,10,12,190));d.text((540,1353),'CASO REAL',font=f,fill=(255,255,255,255),anchor='mm');TAG=np.asarray(im)[1310:1395].astype(np.float32)
    SB=[(C[k]-.05,sub(t)) for t,k in SUB if t not in("24 horas",)];SB.append((C["h24"]-.05,None));SB.sort(key=lambda x:x[0])
    pw=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 15 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}".split(),stdin=subprocess.PIPE);n=0
    for (t0,fn,kw),a,b in zip(S,CUT,CUT[1:]):
        d=b-a;ar={"c":lambda:(d,C["quito"]+.2-a),"t":lambda:(d,a),"m":lambda:(d,a,0),"p":lambda:(d,True)}[kw]() if isinstance(kw,str) else (d,)
        for o in fn(*ar):
            t=n/F;cur=[x for x in SB if x[0]<=t+1e-6]
            if cur and cur[-1][1] is not None and t<VEND+.5:
                s=cur[-1][1];al=s[...,3:]/255*min(1,(t-cur[-1][0]+.034)/.07);y=1400;o=o.copy();z=o[y:y+190].astype(np.float32);o[y:y+190]=(z*(1-al)+s[...,2::-1]*al).astype(np.uint8)
            if t<C['ya']-.06:
                al=TAG[...,3:]/255;o=o.copy();o[1310:1395]=(o[1310:1395]*(1-al)+TAG[...,2::-1]*al).astype(np.uint8)
            pw.stdin.write(np.ascontiguousarray(o).tobytes());n+=1
        print(fn.__name__,round(a,2),round(d,2),flush=True)
    pw.stdin.close();pw.wait();print("total",n/F)
if __name__=="__main__":main(sys.argv[1])
