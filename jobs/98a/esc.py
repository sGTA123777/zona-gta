# Escenarios (se dibujan una vez) y vehiculos
from dib import *
import functools, cv2
def auto_frente(c,x,y,k,f=h("ff4f9a"),pol=False,t=0,cond=None,r=0,placa="ZONA"):
    with en(c,x,y,k,r):
        c.set_source_rgba(.1,.02,.2,.35); ov(c,0,4,300,30); c.fill()
        for s in(-1,1): rr(c,s*205-44,-78,88,82,20); ink(c,h("221a30"),9,None)
        p=[(-168,-262),(-120,-388),(120,-388),(168,-262)]; curva(c,p,True,.2)
        if pol or cond is None: ink(c,h("9fe3f5"),10,None); c.save(); poli(c,[(-60,-390),(-10,-390),(-90,-262),(-140,-262)]); c.set_source_rgba(1,1,1,.5); c.fill(); c.restore()
        else: ink(c,h("7b2f63"),10,None)
        if pol: c.save(); poli(c,[(-150,-300),(-122,-392),(122,-392),(150,-300)]); c.restore(); rr(c,-128,-400,256,24,12); ink(c,h("ffffff"),9,None)
        if cond: cond(c); tr(c,[(-168,-264),(-128,-384),(128,-384),(168,-264)],27,INK,cur=False); tr(c,[(-168,-264),(-128,-384),(128,-384),(168,-264)],11,h("e8f7ff"),cur=False)
        p=[(-232,-120),(-222,-226),(-160,-274),(0,-284),(160,-274),(222,-226),(232,-120),(222,-52),(-222,-52)]; curva(c,p,True,.4); ink(c,f if not pol else h("f6f7ff"),11,(-14,-16),.16,.25)
        if pol: curva(c,[(-120,-268),(0,-276),(120,-268),(136,-170),(0,-160),(-136,-170)],True,.3); ink(c,h("22336f"),8,None); estrella(c,0,-216,30,h("ffd34d"),0,6)
        else: tr(c,[(-120,-262),(-96,-176)],7,INK); tr(c,[(120,-262),(96,-176)],7,INK)
        rr(c,-112,-152,224,54,20); ink(c,h("2b1b3a"),9,None); [tr(c,[(a,-146),(a,-104)],6,h("7d6f95")) for a in range(-84,99,28)]
        for s in(-1,1): ov(c,s*172,-148,40,32); ink(c,h("fff6c2"),9,None); ov(c,s*166,-156,13); c.set_source_rgba(1,1,1,1); c.fill()
        rr(c,-240,-88,480,42,20); ink(c,h("e9e6f5"),9,(-4,-10)); rr(c,-52,-92,104,42,8); ink(c,h("ffd83d"),7,None)
        c.select_font_face("Anton"); c.set_font_size(30); e=c.text_extents(placa); c.move_to(-e[2]/2-e[0],-60); c.set_source_rgba(*INK); c.show_text(placa); c.new_path()
        if pol: luces(c,0,-412,t)
def luces(c,x,y,t,w=104):
    a=int(t*7)%2
    for s,f in((-1,"ff2b4e"),(1,"2f7bff")):
        on=(a==0)==(s<0); rr(c,x+(s-1)*w/2,y-34,w,38,12); ink(c,h(f) if on else mz(h(f),INK,.55),8,None)
        if on: ov(c,x+s*w/2,y-20,170,130); c.set_source(rad(x+s*w/2,y-20,170,(0,h(f,.75)),(1,h(f,0)))); c.fill()
def auto_lado(c,x,y,k,f=h("ff4f9a"),pol=False,t=0,cond=None,r=0,giro=0,de=1,techo=True):
    with en(c,x,y,k,r):
        c.scale(de,1); c.set_source_rgba(.1,.02,.2,.35); ov(c,0,2,330,24); c.fill()
        if cond: cond(c)
        if techo: curva(c,[(-190,-150),(-130,-250),(60,-254),(150,-150)],True,.35); ink(c,f if not pol else h("f6f7ff"),10,(-10,-10)); curva(c,[(-160,-158),(-116,-232),(-36,-236),(-36,-158)],True,.2); ink(c,h("9fe3f5"),8,None); curva(c,[(-12,-158),(-12,-236),(52,-236),(116,-158)],True,.2); ink(c,h("9fe3f5"),8,None)
        else: tr(c,[(96,-160),(56,-236)],22,INK); tr(c,[(96,-160),(56,-236)],9,h("e8f7ff"))
        p=[(-306,-60),(-312,-128),(-280,-158),(150,-164),(278,-134),(312,-96),(306,-44),(-290,-40)]; curva(c,p,True,.4); ink(c,f if not pol else h("f6f7ff"),11,(-10,-16),.16,.25)
        if pol: 
            c.save(); curva(c,p,True,.4); c.clip(); c.rectangle(-190,-200,340,200); c.set_source_rgba(*h("22336f")); c.fill(); c.restore(); curva(c,p,True,.4); c.set_line_width(11); c.set_source_rgba(*INK); c.stroke(); estrella(c,-24,-98,36,h("ffd34d"),0,7)
        else: tr(c,[(-60,-158),(-64,-52)],6,INK); tr(c,[(110,-158),(104,-52)],6,INK); tr(c,[(-290,-92),(292,-92)],8,(1,1,1,.55)); tr(c,[(-46,-128),(-18,-128)],10,INK)
        ov(c,296,-108,17,22); ink(c,h("fff6c2"),8,None); rr(c,-316,-130,24,40,8); ink(c,h("ff2b4e"),8,None)
        for s in(-1,1):
            ov(c,s*188,-42,60); ink(c,h("221a30"),9,None); ov(c,s*188,-42,31); ink(c,h("e9e6f5"),7,None); [tr(c,[(s*188,-42),(s*188+26*cos(giro+j*2.09),-42+26*sin(giro+j*2.09))],7,INK) for j in range(3)]
        if pol: luces(c,-26,-248,t,74)
def heli(c,x,y,k,t,haz=None):
    with en(c,x,y+sin(t*5)*8,k,.06*sin(t*3)):
        tr(c,[(-120,-10),(-330,-56)],56,INK); tr(c,[(-120,-10),(-330,-56)],36,h("27408f")); curva(c,[(-320,-50),(-372,-128),(-340,-134),(-296,-64)],True,.3); ink(c,h("f6f7ff"),9,None)
        a=t*40; tr(c,[(-344-50*cos(a),-82-50*sin(a)),(-344+50*cos(a),-82+50*sin(a))],12,INK)
        curva(c,[(-150,-20),(-90,-96),(40,-104),(140,-40),(150,40),(60,86),(-90,76)],True,.55); ink(c,h("3b62d6"),11,(-14,-16),.17,.25)
        curva(c,[(24,-88),(120,-34),(134,24),(30,24)],True,.4); ink(c,h("9fe3f5"),9,None); estrella(c,-52,4,36,h("ffd34d"),0,7)
        for s in(-80,50): tr(c,[(s,80),(s-6,122)],12,INK)
        tr(c,[(-140,126),(100,126),(136,104)],16,INK); tr(c,[(-10,-100),(-10,-136)],20,INK)
        w=300*abs(cos(t*31))+60; tr(c,[(-10-w,-138),(-10+w,-138)],16,INK); ov(c,-10,-138,310,17); c.set_source_rgba(.2,.1,.3,.22); c.fill(); ov(c,86,92,26,20); ink(c,h("fff6c2"),8,None)
def jet(c,x,y,k,r=0,t=0,fuego=1,cond=None,de=1):
    with en(c,x,y,k,r):
        c.scale(de,1)
        if fuego:
            q=1+.25*sin(t*50); curva(c,[(-318,-34),(-430-130*q*fuego,0),(-318,34)],True,.4); ink(c,h("ff8a1f"),8,None); curva(c,[(-318,-20),(-390-60*q*fuego,0),(-318,20)],True,.4); c.set_source_rgba(*h("fff3b0")); c.fill()
        curva(c,[(-300,-20),(-352,-172),(-262,-172),(-170,-34)],True,.15); ink(c,h("c43fff"),10,(-8,-8))
        if cond: cond(c)
        curva(c,[(-6,-46),(60,-122),(150,-112),(206,-34)],True,.5); c.set_source_rgba(.65,.93,1,.42); c.fill_preserve(); c.set_line_width(10); c.set_source_rgba(*INK); c.stroke(); tr(c,[(66,-98),(110,-98)],9,(1,1,1,.8))
        curva(c,[(-320,-44),(-60,-56),(200,-44),(360,14),(200,50),(-300,46)],True,.5); ink(c,h("e9e6f5"),11,(-10,-16),.18,.2); curva(c,[(236,-32),(360,14),(236,40)],True,.4); ink(c,h("ff4f9a"),9,None)
        tr(c,[(-300,6),(222,6)],15,h("ff4f9a")); curva(c,[(-130,20),(50,20),(-90,140),(-196,140)],True,.12); ink(c,h("c43fff"),10,(-8,-10)); rr(c,-338,-40,40,82,10); ink(c,h("4a3f63"),9,None)
def palma(c,x,y,k=1,r=0,osc=0):
    q=(lambda f:mz(f,h("3a1660"),osc)); 
    with en(c,x,y,k,r):
        curva(c,[(-22,0),(-8,-200),(10,-420),(34,-420),(24,-200),(24,0)],True,.5); ink(c,q(h("b5714b")),9,(-10,0)); [tr(c,[(-14+i*3,-50-i*52),(18+i*2,-56-i*52)],6,q(h("7c4632"))) for i in range(7)]
        for a,l in((-2.95,190),(-2.5,210),(-.2,190),(-.65,210),(-1.2,170),(-1.95,175),(-3.35,150),(.25,150)):
            ex,ey=22+l*cos(a),-424+l*sin(a)*.8+l*.38; mx,my=22+l*.55*cos(a),-424+l*.62*sin(a)-22
            curva(c,[(22,-430),(mx,my-20),(ex,ey),(mx+6,my+26)],True,.5); ink(c,q(h("2fb56a")),8,(-4,-12),.2)
        for a in(-6,24,48): ov(c,a,-406,15); ink(c,q(h("8a4a22")),7,None)
def edif(c,x,y,w,hh,f,tipo=0,seed=0,osc=0,noche=False):
    R=random.Random(seed); f=mz(f,h("3a1660"),osc); rr(c,x,y-hh,w,hh+20,10); ink(c,f,9,(-22,0),.14)
    if tipo==1: rr(c,x+w*.2,y-hh-60,w*.6,64,10); ink(c,f,9,(-14,0),.14); tr(c,[(x+w*.5,y-hh-60),(x+w*.5,y-hh-150)],9,INK); ov(c,x+w*.5,y-hh-154,10); c.set_source_rgba(*h("ff2b4e")); c.fill()
    if tipo==2: ov(c,x+w/2,y-hh,w*.3,40); c.save(); c.rectangle(x,y-hh-60,w,58); c.clip(); ov(c,x+w/2,y-hh,w*.3,46); ink(c,mz(f,h("ffffff"),.3),9,None); c.restore(); tr(c,[(x+8,y-hh+34),(x+w-8,y-hh+34)],12,h("22d3c5") if seed%2 else h("ff4f9a"))
    n=max(2,int(w/62)); m=int((hh-90)/76); ww=w/n
    for i in range(n):
        for j in range(m):
            on=R.random()<(.62 if noche else .45); a,b=x+i*ww+ww*.22,y-hh+66+j*76; rr(c,a,b,ww*.56,44,6); c.set_source_rgba(*(h("ffe58a") if on else mz(f,h("2a1050"),.45))); c.fill()
def tejido(s,f=5):          # grano de papel, solo en fondos
    a=np.ndarray((s.get_height(),s.get_width(),4),np.uint8,s.get_data()); r=np.random.default_rng(1); n=cv2.GaussianBlur(r.normal(0,1,a.shape[:2]).astype(np.float32),(0,0),1.1)*f*2.2
    if s.get_format()==C.FORMAT_RGB24: a[...,:3]=np.clip(a[...,:3].astype(np.float32)+n[...,None],0,255).astype(np.uint8)
    s.mark_dirty(); return s
HZ=820
def cielo(c,w,hh,cols,y1=HZ+120): c.set_source(lin(0,0,0,y1,*[(o,h(k)) for o,k in cols])); c.rectangle(0,0,w,hh); c.fill()
TARDE=[(0,"3b1a78"),(.38,"b1379b"),(.68,"ff6f86"),(1,"ffc27a")]; NOCHE=[(0,"0d0a33"),(.5,"2a1766"),(1,"7a2f8f")]
def sol(c,x,y,r):
    ov(c,x,y,r*2.3); c.set_source(rad(x,y,r*2.3,(0,h("ffe9a0",.7)),(1,h("ffb070",0)))); c.fill(); c.save(); ov(c,x,y,r); c.clip(); c.set_source(lin(0,y-r,0,y+r,(0,h("fff3a6")),(1,h("ff7fa0")))); c.paint(); c.restore()
@functools.lru_cache(None)
def bg(n):
    s,c=lienzo(); 
    if n in("calle","calle_n"):
        N=n=="calle_n"; cielo(c,W,H,NOCHE if N else TARDE)
        if N: R=random.Random(4); c.set_source_rgba(1,1,1,.8); [(ov(c,R.random()*W,R.random()*560,R.choice((2,3,4))),c.fill()) for _ in range(70)]
        else: sol(c,540,HZ-170,190)
        R=random.Random(7)
        for i in range(9): edif(c,-20+i*126,HZ+10,118,130+R.random()*260,h(R.choice(("ff8fb8","8fd8e8","ffd08a","c79bff"))),R.randrange(3),i,.62 if N else .42,N)
        for lado in(-1,1):       # edificios que se acercan
            for i,(a,b,hh,f) in enumerate(((210,330,430,"8fe0e0"),(330,470,700,"ffb36b"),(470,700,1000,"ff8fc0"))):
                xs=[540+lado*a,540+lado*b]; y0=HZ+(a-150)*.55; y1=HZ+(b-150)*.55; p=[(xs[0],y0),(xs[0],HZ-hh*.5),(xs[1],HZ-hh*.86),(xs[1],y1)]
                poli(c,p); ink(c,mz(h(f),h("3a1660"),.5 if N else .12),9,None); c.save(); poli(c,p); c.clip()
                for u in range(3):
                    for v in range(9):
                        q=lambda uu,vv:(xs[0]+(xs[1]-xs[0])*uu,(HZ-hh*.5+(-hh*.36)*uu)*(1-vv)+(y0+(y1-y0)*uu)*vv); uu,vv=.1+u*.3,.07+v*.1
                        poli(c,[q(uu,vv),q(uu+.18,vv),q(uu+.18,vv+.055),q(uu,vv+.055)]); c.set_source_rgba(*(h("ffe58a") if (u*7+v*3+i)%5<(3 if N else 2) else h("3a1660",.5))); c.fill()
                c.restore()
        c.set_source(lin(0,HZ,0,H,(0,h("c98aa8" if not N else "4a3570")),(1,h("e9b9a8" if not N else "6a4d8f")))); c.rectangle(0,HZ,W,H); c.fill()
        poli(c,[(500,HZ),(580,HZ),(1500,H),(-420,H)]); c.set_source(lin(0,HZ,0,H,(0,h("6b4c86" if not N else "2c2350")),(1,h("41305f" if not N else "1e1840")))); c.fill()
        for sg in(-1,1): poli(c,[(540+sg*40,HZ),(540+sg*43,HZ),(540+sg*1010,H),(540+sg*940,H)]); c.set_source_rgba(*h("fff0dc")); c.fill()
        c.set_source_rgba(*INK); c.rectangle(0,HZ-4,W,8); c.fill()
    elif n=="cielo": cielo(c,W,H,TARDE,1300); sol(c,760,760,170)
    elif n=="cielo_n": cielo(c,W,H,NOCHE,1300); R=random.Random(4); c.set_source_rgba(1,1,1,.8); [(ov(c,R.random()*W,R.random()*800,R.choice((2,3,4))),c.fill()) for _ in range(90)]
    elif n=="azul":
        cielo(c,W,H,[(0,"2a63d8"),(.55,"5fc0ff"),(1,"d5f4ff")],1500); sol(c,850,330,110)
    elif n=="rojo": 
        c.set_source_rgba(*h("e0284f")); c.paint()
        for i in range(26): a=i*2*pi/26; poli(c,[(540,900),(540+1700*cos(a),900+1700*sin(a)),(540+1700*cos(a+.12),900+1700*sin(a+.12))]); c.set_source_rgba(*h("ff6a55")); c.fill()
        ov(c,540,900,900); c.set_source(rad(540,900,900,(0,h("ffd34d",.75)),(1,h("ffd34d",0)))); c.fill()
    elif n in("cuarto","cuarto_n"):
        N=n=="cuarto_n"; c.set_source(lin(0,0,0,1400,(0,h("46328f")),(1,h("8a4fc0")))); c.paint()
        for i in range(0,W,120): c.set_source_rgba(1,1,1,.045); c.rectangle(i,0,60,1420); c.fill()
        tr(c,[(-20,120),(W+20,120)],40,h("22d3c5",.25)); tr(c,[(-20,120),(W+20,120)],16,h("8ffff4"))
        rr(c,70,230,330,430,16); ink(c,h("fff0dc"),12,None); c.save(); rr(c,94,254,282,382,8); c.clip(); c.translate(94,254); c.scale(.262,.262); c.set_source_surface(bg("calle_n" if N else "cielo"),0,0); c.paint(); c.restore(); tr(c,[(235,250),(235,640)],14,INK); tr(c,[(235,250),(235,640)],5,h("fff0dc")); 
        with en(c,235,640,.34): palma(c,130,60,1.2,0,.5)
        for x,y,w,hh,f,r in((690,230,210,290,"ff7a59",-.05),(910,300,150,210,"22d3c5",.06)):
            with en(c,x+w/2,y+hh/2,1,r): rr(c,-w/2,-hh/2,w,hh,8); ink(c,h(f),9,(-8,-8)); estrella(c,0,-20,w*.27,h("ffd83d"),0,8); tr(c,[(-w*.3,hh*.34),(w*.3,hh*.34)],14,(1,1,1,.9))
        rr(c,560,640,540,30,8); ink(c,h("ffb36b"),10,None)
        for i,f in enumerate(("ff4f9a","ffd83d","22d3c5","ff7a59","c79bff")): rr(c,590+i*50,540+(i%2)*18,42,100-(i%2)*18,6); ink(c,h(f),8,(-6,0))
        ov(c,940,600,40); ink(c,h("fff"+"0dc"),9); tr(c,[(905,585),(975,615)],6,INK)
        c.set_source_rgba(*h("5a3a2e")); c.rectangle(0,1420,W,500); c.fill(); [tr(c,[(0,1420+i*84),(W,1420+i*84)],6,h("452a24")) for i in range(1,7)]; tr(c,[(0,1420),(W,1420)],22,INK); tr(c,[(0,1414),(W,1414)],9,h("fff0dc"))
        ov(c,540,1700,560,130); ink(c,h("ff7ab0"),10,None); ov(c,540,1700,440,92); c.set_source_rgba(*h("ffb3d1")); c.fill()
        if N: c.set_source_rgba(.04,.02,.18,.62); c.paint()
    elif n=="callejon":
        c.set_source(lin(0,0,0,H,(0,h("2a1766")),(1,h("6b3a86")))); c.paint(); R=random.Random(2)
        for j in range(24):
            for i in range(-1,9): 
                rr(c,i*140+(j%2)*70,j*60,132,52,8); c.set_source_rgba(*mz(h("9a4f8f"),h("5d2f7d"),R.random()*.9)); c.fill()
        c.set_source_rgba(.06,.02,.2,.35); c.rectangle(0,0,W,1440); c.fill(); rr(c,90,180,300,250,16); ink(c,h("2b1b4d"),11,None); [tr(c,[(110+k*52,190),(110+k*52,420)],8,h("7d6f95")) for k in range(6)]
        tr(c,[(760,240),(760,170),(840,150)],20,INK); ov(c,850,170,46,30); ink(c,h("ffe58a"),9,None); poli(c,[(810,190),(890,190),(1300,1500),(420,1500)]); c.set_source(lin(0,190,0,1500,(0,h("ffe58a",.5)),(1,h("ffe58a",.05)))); c.fill()
        c.set_source_rgba(*h("3c2a63")); c.rectangle(0,1440,W,500); c.fill(); tr(c,[(0,1440),(W,1440)],12,INK); ov(c,250,1760,240,40); c.set_source_rgba(*h("7f6fc9",.6)); c.fill()
    elif n in("plaza","plaza_t"):
        T=n=="plaza_t"; cielo(c,W,H,TARDE if T else NOCHE,1250); R=random.Random(5)
        if T: sol(c,300,900,150)
        for i in range(6): edif(c,-40+i*200,1210,190,360+R.random()*560,h(R.choice(("ff8fb8","8fd8e8","ffb36b","c79bff"))),R.randrange(3),i+3,.2 if T else .5,True)
        c.set_source(lin(0,1200,0,H,(0,h("c98aa8" if T else "4b3a86")),(1,h("8a5f9a" if T else "2a2258")))); c.rectangle(0,1200,W,800); c.fill(); tr(c,[(0,1200),(W,1200)],12,INK)
        tr(c,[(-10,1262),(W+10,1262)],10,(1,1,1,.25)); [poli(c,[(540+(i-3)*150-40,1330),(540+(i-3)*150+40,1330),(540+(i-3)*260+70,H),(540+(i-3)*260-70,H)]) or c.set_source_rgba(1,1,1,.16) or c.fill() for i in range(7)]
    elif n=="pasillo":
        c.set_source(lin(0,0,W,0,(0,h("171040")),(1,h("2b1f66")))); c.paint(); [(c.set_source_rgba(1,1,1,.03),c.rectangle(i,0,50,1500),c.fill()) for i in range(0,W,100)]
        poli(c,[(0,1500),(W,1500),(W,H),(0,H)]); c.set_source_rgba(*h("120b30")); c.fill(); tr(c,[(0,1500),(W,1500)],12,INK)
        for x,y,w,hh in((90,420,190,240),(330,350,150,190)): rr(c,x,y,w,hh,8); ink(c,h("6b4c86"),10,None); rr(c,x+22,y+22,w-44,hh-44,4); c.set_source_rgba(*h("3a2a70")); c.fill(); ov(c,x+w/2,y+hh/2,w*.2); c.set_source_rgba(*h("8a6fb8")); c.fill()
        rr(c,680,330,340,1180,10); ink(c,h("0c0824"),14,None); poli(c,[(930,340),(1010,340),(1010,1500),(930,1500)]); c.set_source(lin(930,0,1010,0,(0,h("37e0ff",.0)),(1,h("7ff4ff",.95)))); c.fill()
        poli(c,[(960,1506),(1016,1506),(700,H),(180,H)]); c.set_source(lin(0,1500,0,H,(0,h("7ff4ff",.55)),(1,h("37a0ff",.06)))); c.fill()
    elif n=="sala":
        c.set_source_rgba(*h("150d3c")); c.paint(); ov(c,540,760,1000); c.set_source(rad(540,760,1000,(0,h("5fb8ff",.75)),(.5,h("5a4fd8",.4)),(1,h("2a1766",0)))); c.fill()
        c.set_source_rgba(*h("0f0930")); c.rectangle(0,1360,W,600); c.fill(); poli(c,[(230,1360),(850,1360),(1200,H),(-120,H)]); c.set_source(lin(0,1360,0,H,(0,h("7fc8ff",.5)),(1,h("7fc8ff",.03)))); c.fill()
        rr(c,150,1090,780,150,14); ink(c,h("3a2a6a"),12,None); 
    c.new_path(); return tejido(s)
@functools.lru_cache(None)
def capa(n):               # tiras que corren de lado (2160 de ancho, se repiten)
    s,c=lienzo(2160,H,C.FORMAT_ARGB32); R=random.Random(3)
    if n=="lejos": [edif(c,i*180+6,1300,168,240+R.random()*430,h(R.choice(("ff8fb8","8fd8e8","ffb36b","c79bff"))),R.randrange(3),i,.5) for i in range(12)]
    if n=="cerca":
        [edif(c,i*360+14,1300,300,330+R.random()*300,h(R.choice(("ff8fc0","8fe0e0","ffc46b","c9a0ff"))),2,i+20,.05) for i in range(6)]; [palma(c,i*360+338,1310,.95,.03*(i%3-1)) for i in range(6)]
    return s
def piso_lado(c,x):
    c.set_source_rgba(*h("f0c4a8")); c.rectangle(0,1296,W,70); c.fill(); tr(c,[(0,1296),(W,1296)],10,INK); tr(c,[(0,1366),(W,1366)],10,INK)
    c.set_source(lin(0,1366,0,H,(0,h("5b4180")),(1,h("33264f")))); c.rectangle(-60,1370,W+120,700); c.fill()
    for i in range(-1,5): a=(i*380-x)%1900-380; rr(c,a,1580,210,22,6); c.set_source_rgba(*h("ffe14d")); c.fill()
def tira(c,n,x,y=0):
    x=x%2160
    for q in(-x,2160-x):
        if q<W: c.set_source_surface(capa(n),q,y); c.paint()
def fondo(c,n,x=0,y=0): c.set_source_surface(bg(n),x,y); c.get_source().set_extend(C.EXTEND_PAD); c.paint()
def calle_mov(c,z,vel=1):          # rayas y palmas que vienen hacia la camara
    for i in range(9):
        a=((i/9+z)%1); b=min(1,a+.045); f=lambda q:HZ+(H-HZ)*q**2.2; g=lambda q:(f(q)-HZ)*.055+2
        poli(c,[(540-g(a),f(a)),(540+g(a),f(a)),(540+g(b),f(b)),(540-g(b),f(b))]); c.set_source_rgba(*h("ffe14d")); c.fill()
def palmas_mov(c,z,noche=0):
    for i in range(4):
        a=((i/4+z)%1)**2.4
        for s in(-1,1):
            if a>.004: palma(c,540+s*(70+760*a),HZ+8+760*a,.12+1.75*a,0,noche)
def lineas(c,t,n=26,f=(1,1,1,.55),r0=430,cx=540,cy=900):
    R=random.Random(int(t*15))
    for _ in range(n): a=R.random()*2*pi; r=r0+R.random()*260; w=.010+R.random()*.016; poli(c,[(cx+r*cos(a),cy+r*1.35*sin(a)),(cx+1500*cos(a-w),cy+1500*sin(a-w)),(cx+1500*cos(a+w),cy+1500*sin(a+w))]); c.set_source_rgba(*f); c.fill()
def humo(c,x,y,r,t,f=h("fff0dc"),n=7,seed=0):
    R=random.Random(seed)
    for i in range(n): a=i*2*pi/n+R.random(); q=r*(.55+.5*R.random()); ov(c,x+r*.75*cos(a)*(1+t),y+r*.6*sin(a)*(1+t)-t*r*.5,q*(1-.4*t)); c.set_line_width(16); c.set_source_rgba(*INK); c.stroke()
    R=random.Random(seed)
    for i in range(n): a=i*2*pi/n+R.random(); q=r*(.55+.5*R.random()); ov(c,x+r*.75*cos(a)*(1+t),y+r*.6*sin(a)*(1+t)-t*r*.5,q*(1-.4*t)); c.set_source_rgba(*f); c.fill()
    ov(c,x,y-t*r*.5,r*.8); c.fill()
def explo(c,x,y,r,t):
    for q,f,a in((1.,"ff5a1f",0),(.74,"ffb21f",.2),(.46,"fff3b0",.4)):
        n=13; p=[]
        for i in range(2*n): R=random.Random(i*7+int(t*12)); k=r*q*(1 if i%2==0 else .66)*(.86+.28*R.random()); p.append((x+k*cos(i*pi/n+a),y+k*sin(i*pi/n+a)))
        poli(c,p); ink(c,h(f),11 if q==1. else 0,None)
def coco(c,x,y,k=1,ab=.1,hielo=0,mira=(0,0),manos=0):
    V=mz(h("4fb54a"),h("9adfff"),hielo*.6); D=mz(h("2e7d3c"),h("6fb8e8"),hielo*.6)
    with en(c,x,y,k):
        for q in(-150,70): curva(c,[(q-40,20),(q+40,20),(q+84,92),(q-52,92)],True,.4); ink(c,V,10,(-6,-6))
        curva(c,[(-470,30),(-330,-60),(-140,-150),(60,-150),(130,-60),(110,50),(-60,74),(-300,60)],True,.5); ink(c,V,11,(-12,-20)); c.save(); curva(c,[(-470,30),(-330,-60),(-140,-150),(60,-150),(130,-60),(110,50),(-60,74),(-300,60)],True,.5); c.clip(); ov(c,-60,86,330,64); c.set_source_rgba(*mz(h("d6e88a"),h("c8f0ff"),hielo*.6)); c.fill(); c.restore()
        [poli(c,[(-350+i*66,-58-i*17),(-318+i*66,-126-i*17),(-284+i*66,-72-i*17)]) or ink(c,D,8,None) for i in range(6)]
        if manos: [tubo(c,[([(q-10,-30),(q-46-20*(q<0),-150-60*manos)],44)],V,10) or mano(c,q-46-20*(q<0),-160-60*manos,-pi/2+(-.25 if q<0 else .2),'abre',V,1.15) for q in(-150,-20)]
        a=ab*.62
        with en(c,80,-10,1,.10+a*.35): curva(c,[(-40,-20),(180,-6),(350,4),(372,44),(180,72),(-10,66)],True,.45); ink(c,V,11,(-6,-14)); [poli(c,[(70+i*48,2),(92+i*48,-36),(114+i*48,2)]) or ink(c,(1,1,1,1),7,None) for i in range(6)]
        with en(c,70,-56,1,-a):
            curva(c,[(-90,10),(-70,-100),(50,-106),(190,-74),(340,-78),(384,-36),(364,10),(150,16)],True,.5); ink(c,V,11,(-8,-18)); [poli(c,[(90+i*48,8),(110+i*48,46),(132+i*48,8)]) or ink(c,(1,1,1,1),7,None) for i in range(6)]
            ov(c,344,-56,11,9); c.set_source_rgba(*INK); c.fill(); ov(c,10,-106,46,50); ink(c,(1,1,1,1),10,None); ov(c,16+mira[0]*16,-104+mira[1]*16,19); c.set_source_rgba(*INK); c.fill(); ov(c,10+mira[0]*16,-112+mira[1]*16,6); c.set_source_rgba(1,1,1,1); c.fill()
def turista(c,x,y,k=1,r=0,mi=(-150,-520),md=(150,-520),hielo=0,**f):
    pl=mz(h("ffc9a3"),h("9adfff"),hielo*.55)
    with en(c,x,y,k,r):
        for s in(-1,1): tubo(c,[([(s*40,-170),(s*46,-40)],36)],pl); rr(c,s*46-30,-36,66,34,14); ink(c,h("8a5a3a"),8,None)
        rr(c,-86,-220,172,86,20); ink(c,h("e8d9b0"),9); p=[(-98,-376),(-40,-396),(40,-396),(98,-376),(112,-280),(98,-200),(-98,-200),(-112,-280)]; curva(c,p,True,.4); ink(c,mz(h("ffd83d"),h("9adfff"),hielo*.5),10,(-14,-12)); [estrella(c,a,b,19,h("22b57a"),.3,0) for a,b in((-60,-330),(56,-300),(-30,-250),(64,-232))]
        brazo(c,(-90,-350),mi,100,100,1,42,pl,mz(h("ffd83d"),h("9adfff"),hielo*.5),.42,"abre",None); brazo(c,(90,-350),md,100,100,-1,42,pl,mz(h("ffd83d"),h("9adfff"),hielo*.5),.42,"abre",None,-1)
        [ (ov(c,s*118,-490,20,26),ink(c,pl,8)) for s in(-1,1)]; curva(c,[(-116,-560),(0,-610),(116,-560),(118,-470),(56,-402),(0,-394),(-56,-402),(-118,-470)],True,.5); ink(c,pl,10,(-12,-14))
        with en(c,0,-510): ojos(c,0,48,42,46,f.get("mira",(0,.3)),1,pup=.3,piel=pl); boca(c,0,74,f.get("bq","grito"),40,f.get("bo",.6)); cejas(c,-62,48,30,-.6,12,h("b5651d"))
        ov(c,0,-584,176,30); ink(c,h("f4e2b8"),10,(0,-8)); curva(c,[(-96,-590),(-84,-680),(0,-696),(84,-680),(96,-590)],True,.4); ink(c,h("f4e2b8"),10,(-10,-10)); tr(c,[(-92,-606),(0,-596),(92,-606)],20,h("ff4f9a"))
def mapa(c,x,y,r,t):
    c.save(); ov(c,x,y,r); c.clip(); c.set_source_rgba(*h("2a63a8")); c.paint(); c.translate(x,y); c.rotate(-.4+t*.12); c.translate(-(t*40)%90,0); c.set_source_rgba(*h("4b6b52")); c.rectangle(-300,-300,440,700); c.fill()
    for i in range(-4,5): tr(c,[(i*90,-300),(i*90,300)],15,h("e8e6f0")); tr(c,[(-400,i*80),(400,i*80)],11,h("bdb8cf"))
    c.restore(); ov(c,x,y,r); c.set_line_width(12); c.set_source_rgba(*INK); c.stroke(); poli(c,[(x,y-20),(x+15,y+16),(x,y+7),(x-15,y+16)]); ink(c,(1,1,1,1),6,None)
def stars(c,n,t=9,y=210,x1=1010,par=0):
    for i in range(5):
        on=i<n; z=1+.35*max(0,1-(t-(i*.0))/.2) if on and i==n-1 else 1
        if par and on and int(t*6)%2: on=False
        estrella(c,x1-(4-i)*82,y,38*z,h("ffd83d") if on else h("ffffff",.28),0,8)
