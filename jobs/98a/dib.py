# Dibujo propio en cairo: tinta gruesa, sombra de corte y personajes originales (Chavo, Mama, Policia, Turista, Coco)
import cairocffi as C, math, numpy as np, random
W,H=1080,1920
sin,cos,pi=math.sin,math.cos,math.pi
def h(x,a=1.): return (int(x[0:2],16)/255,int(x[2:4],16)/255,int(x[4:6],16)/255,a)
INK=h("1d1030"); PIEL=h("e9a878"); PIELM=h("d9976a"); 
def mz(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ss(x,a=0.,b=1.): x=cl((x-a)/(b-a)); return x*x*(3-2*x)
def pop(x,d=.18):            # entra pasandose un poco
    x=cl(x/d); return 1+2.2*(x-1)**3+1.2*(x-1)**2 if x<1 else 1.
def curva(c,p,cerr=True,k=.5):
    k=min(k,.56); n=len(p); c.new_sub_path(); c.move_to(*p[0]); q=lambda i:p[i%n] if cerr else p[cl(i,0,n-1)]
    for i in range(n if cerr else n-1):
        a,b,d,e=q(i-1),q(i),q(i+1),q(i+2)
        c.curve_to(b[0]+(d[0]-a[0])*k/3,b[1]+(d[1]-a[1])*k/3,d[0]-(e[0]-b[0])*k/3,d[1]-(e[1]-b[1])*k/3,*d)
    if cerr: c.close_path()
def poli(c,p,cerr=True):
    c.new_sub_path(); c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; cerr and c.close_path()
def ov(c,x,y,rx,ry=None,r=0.):
    ry=rx if ry is None else ry; c.save(); c.translate(x,y); c.rotate(r); c.scale(max(rx,.01),max(ry,.01)); c.new_sub_path(); c.arc(0,0,1,0,2*pi); c.restore()
def rr(c,x,y,w,hh,r):
    r=min(r,w/2,hh/2); c.new_sub_path(); c.arc(x+w-r,y+r,r,-pi/2,0); c.arc(x+w-r,y+hh-r,r,0,pi/2); c.arc(x+r,y+hh-r,r,pi/2,pi); c.arc(x+r,y+r,r,pi,1.5*pi); c.close_path()
def ink(c,f,lw=9,sh=(-14,-16),a=.17,luz=0,tinta=INK):       # rellena, sombra de corte, luz de orilla y tinta
    p=c.copy_path(); c.set_source_rgba(*f) if isinstance(f,tuple) else c.set_source(f); c.fill()
    if sh or luz:
        c.save(); c.append_path(p); c.clip()
        if sh:
            c.save(); c.translate(*sh); c.append_path(p); c.restore(); c.rectangle(-4000,-4000,8000,8000); c.set_fill_rule(C.FILL_RULE_EVEN_ODD); c.set_source_rgba(.13,.02,.25,a); c.fill(); c.set_fill_rule(C.FILL_RULE_WINDING)
        if luz:
            c.save(); c.translate(11,11); c.append_path(p); c.restore(); c.rectangle(-4000,-4000,8000,8000); c.set_fill_rule(C.FILL_RULE_EVEN_ODD); c.set_source_rgba(1,.95,.8,luz); c.fill(); c.set_fill_rule(C.FILL_RULE_WINDING)
        c.restore()
    if lw: c.append_path(p); c.set_source_rgba(*tinta); c.set_line_width(lw); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
    c.new_path()
def tr(c,p,w,f,cerr=False,cur=True):   # trazo suelto redondo
    (curva(c,p,cerr) if cur and len(p)>2 else poli(c,p,cerr)); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(w); c.set_source_rgba(*f); c.stroke()
def tubo(c,ps,f,lw=9,sombra=True):     # ps=[(pts,ancho)] un solo contorno para todos
    for p,w in ps: tr(c,p,w+2*lw,INK)
    for p,w in ps: tr(c,p,w,f)
    if sombra:
        for p,w in ps: tr(c,[(x+w*.22,y+w*.18) for x,y in p],w*.5,(.13,.02,.25,.13))
def lin(x0,y0,x1,y1,*st):
    g=C.LinearGradient(x0,y0,x1,y1); [g.add_color_stop_rgba(o,*k) for o,k in st]; return g
def rad(x,y,r,*st):
    g=C.RadialGradient(x,y,0,x,y,r); [g.add_color_stop_rgba(o,*k) for o,k in st]; return g
class en:                              # with en(c,x,y,escala,giro)
    def __init__(s,c,x=0,y=0,k=1,r=0,ky=None): s.a=(c,x,y,k,r,ky)
    def __enter__(s): c,x,y,k,r,ky=s.a; c.save(); c.translate(x,y); c.rotate(r); c.scale(k,k if ky is None else ky); return c
    def __exit__(s,*_): s.a[0].restore()
def ik(a,b,l1,l2,d):
    dx,dy=b[0]-a[0],b[1]-a[1]; D=cl(math.hypot(dx,dy),1,l1+l2-.5); t=math.atan2(dy,dx); q=math.acos(cl((l1*l1+D*D-l2*l2)/(2*l1*D),-1,1))
    return (a[0]+l1*cos(t+d*q),a[1]+l1*sin(t+d*q)),(a[0]+D*cos(t),a[1]+D*sin(t))
# ---------- cara
def ojos(c,y,sep,rx,ry,mira=(0,0),ab=1.,lid=0.,ira=0.,pup=.46,pest=False,dx=0,iris=h("3b2115"),piel=PIEL,brillo=None):
    for s in (-1,1):
        x=dx+s*sep; rrx=rx*(1-.16*cl(dx*s/60,-1,1)) 
        if ab<.14:
            tr(c,[(x-rrx,y+4),(x,y+13),(x+rrx,y+4)],10,INK); 
            if pest: tr(c,[(x+s*rrx,y+4),(x+s*(rrx+17),y+13)],8,INK)
            continue
        ov(c,x,y,rrx,ry*ab); c.set_source_rgba(1,1,1,1); c.fill_preserve(); c.save(); c.clip()
        if brillo: c.set_source_rgba(*brillo); c.paint()
        else:
            px,py=x+mira[0]*rrx*.5,y+mira[1]*ry*.5; r=rx*pup
            ov(c,px,py,r,r*1.12); c.set_source_rgba(*iris); c.fill(); ov(c,px,py,r*.62,r*.7); c.set_source_rgba(.05,.02,.08,1); c.fill()
            ov(c,px-r*.34,py-r*.42,r*.33); c.set_source_rgba(1,1,1,1); c.fill(); ov(c,px+r*.3,py+r*.36,r*.15); c.fill()
        if lid or ira:
            t=y-ry*ab+2*ry*ab*lid; poli(c,[(x-rx*1.3,y-ry*2),(x+rx*1.3,y-ry*2),(x+rx*1.3,t+(-s)*ira*ry*.55*1.0),(x-rx*1.3,t+s*ira*ry*.55)]); c.set_source_rgba(*mz(piel,h("7a3a4a"),.22)); c.fill_preserve(); c.set_line_width(9); c.set_source_rgba(*INK); c.stroke()
        c.restore(); ov(c,x,y,rrx,ry*ab); c.set_line_width(9); c.set_source_rgba(*INK); c.stroke()
        if pest:
            for k in (.25,.55): tr(c,[(x+s*rrx*cos(k),y-ry*ab*sin(k)),(x+s*(rrx*cos(k)+20),y-ry*ab*sin(k)-15)],8,INK)
def cejas(c,y,sep,l,ang,gr,f=INK,dx=0,alto=(0,0)):
    for i,s in enumerate((-1,1)):
        x=dx+s*sep; a=ang if not isinstance(ang,tuple) else ang[i]
        tr(c,[(x+s*l,y-a*l*.7-alto[i]),(x,y-7-alto[i]),(x-s*l,y+a*l*.7-alto[i])],gr,f)
def boca(c,x,y,q,w=52,o=.6,lab=None):
    D=h("5b1127")
    if q=="habla" and o<.1: q="recta"
    if q in("habla","grito","risa","ancha"):
        hh=dict(habla=62*o+8,grito=100*o+14,risa=58,ancha=46)[q]; ww=w*(dict(habla=1-.22*o,grito=1.02,risa=1.25,ancha=1.35)[q])
        p=[(x-ww,y-hh*.12),(x,y-hh*(.30 if q!="risa" else -.05)),(x+ww,y-hh*.12),(x+ww*.72,y+hh*.62),(x,y+hh*.95),(x-ww*.72,y+hh*.62)]
        if q in("risa","ancha"): p[0]=(x-ww,y-hh*.35); p[2]=(x+ww,y-hh*.35)
        curva(c,p,True,.9); c.set_source_rgba(*D); c.fill_preserve(); c.save(); c.clip()
        ov(c,x,y+hh*.98,ww*.62,hh*.45); c.set_source_rgba(*h("f0657a")); c.fill()
        rr(c,x-ww*.8,y-hh*.75,ww*1.6,hh*(.62 if q!="ancha" else .85),10); c.set_source_rgba(1,1,1,1); c.fill()
        c.restore(); curva(c,p,True,.9); c.set_line_width(9 if not lab else 15); c.set_source_rgba(*(lab or INK)); c.stroke_preserve() if lab else c.stroke()
        if lab: c.set_line_width(5); c.set_source_rgba(*INK); c.stroke()
    elif q=="recta": tr(c,[(x-w*.7,y),(x,y+2),(x+w*.7,y)],13 if lab else 10,lab or INK); lab and tr(c,[(x-w*.7,y),(x+w*.7,y)],4,INK)
    elif q=="sonrisa": tr(c,[(x-w,y-10),(x,y+20),(x+w,y-10)],15 if lab else 10,lab or INK); lab or tr(c,[(x+w-6,y-18),(x+w+8,y-6)],9,INK); lab and tr(c,[(x-w+4,y-9),(x,y+20),(x+w-4,y-9)],4,INK)
    elif q=="triste": tr(c,[(x-w*.8,y+16),(x,y-10),(x+w*.8,y+16)],10,lab or INK)
    elif q=="tiembla": tr(c,[(x-w,y+4),(x-w*.6,y-9),(x-w*.2,y+8),(x+w*.2,y-9),(x+w*.6,y+8),(x+w,y-4)],10,INK)
    elif q=="dientes":
        rr(c,x-w,y-20,2*w,42,17); ink(c,(1,1,1,1),9,None); tr(c,[(x-w,y),(x+w,y)],5,INK); [tr(c,[(x+w*k,y-19),(x+w*k,y+20)],5,INK) for k in(-.5,0,.5)]
    elif q=="o": ov(c,x,y,w*.36,w*.46); ink(c,D,9,None)
def gota(c,x,y,k=1,f=h("7fd6ff")):
    with en(c,x,y,k): curva(c,[(0,-30),(15,4),(0,20),(-15,4)],True,.9); ink(c,f,6,None); ov(c,-4,4,3,6); c.set_source_rgba(1,1,1,.9); c.fill()
def lagr(c,x,y,l): 
    tr(c,[(x,y),(x-3,y+l*.5),(x,y+l)],26,INK); tr(c,[(x,y),(x-3,y+l*.5),(x,y+l)],15,h("7fd6ff"))
# ---------- manos y brazos
def mano(c,x,y,a,q,f,k=1.,flip=1):
    with en(c,x,y,k,a):
        c.scale(1,flip)      # hacia +x salen los dedos
        P=[([(0,0),(14,0)],58)]
        if q=="abre": P+=[([(20,-20),(66,-40)],19),([(24,-7),(78,-13)],20),([(24,8),(77,15)],20),([(18,20),(62,41)],19),([(-4,-20),(16,-58)],20)]
        elif q=="dedo": P=[([(-2,2),(14,2)],56),([(18,2),(30,2)],22),([(18,20),(28,20)],21)]+[([(12,-20),(92,-24)],25),([(-10,-16),(4,-62)],22)]
        elif q=="dos": P+=[([(20,-14),(82,-27)],22),([(22,4),(84,9)],22)]
        elif q=="medio": P+=[([(20,-14),(82,-27)],22),([(22,4),(84,9)],22),([(16,20),(46,27)],21)]
        tubo(c,P,f,8)
        if q in("puno","dedo","dos","medio"): [tr(c,[(26,yy),(42,yy+1)],6,INK) for yy in ((-10,4,17) if q=="puno" else (-9,11) if q=="dedo" else (19,))]
def brazo(c,a,b,l1,l2,d,w,piel,manga,fm=1.,mn="puno",ma=None,flip=1,mk=1.,puno=None):
    e,b=ik(a,b,l1,l2,d); ang=math.atan2(b[1]-e[1],b[0]-e[0]) if ma is None else ma
    if fm<1: tubo(c,[([a,e,b],w*.72)],piel)
    mano(c,b[0],b[1],ang,mn,piel,mk,flip)
    m=(e[0]+(b[0]-e[0])*max(0,fm*2-1.12),e[1]+(b[1]-e[1])*max(0,fm*2-1.12)) if fm>.5 else (a[0]+(e[0]-a[0])*fm*2,a[1]+(e[1]-a[1])*fm*2)
    tubo(c,[([a,e,m] if fm>.5 else [a,m],w)],manga)
    if puno and fm>.5: tubo(c,[([m,(m[0]+(b[0]-e[0])*.03,m[1]+(b[1]-e[1])*.03)],w*1.12)],puno,9,False)
    return b,ang
# ---------- props
def chancla(c,x,y,r=0,k=1.,canto=False,f=h("ff4f9a")):
    with en(c,x,y,k,r):
        p=[(-92,-20),(-30,-34),(48,-46),(96,-22),(98,22),(48,44),(-30,30),(-92,20)]
        c.save(); c.translate(5,13); curva(c,p,True,.9); ink(c,h("b52a68"),9,None); c.restore()
        curva(c,p,True,.9); ink(c,f,9,(-8,-9)); curva(c,[(-70,-12),(-20,-20),(45,-30),(76,-10),(76,12),(45,28),(-20,18),(-70,12)],True,.9); c.set_source_rgba(1,.75,.88,.75); c.fill()
        for s in(-1,1): tr(c,[(62,0),(24,s*26),(-14,s*38)],25,INK); tr(c,[(62,0),(24,s*26),(-14,s*38)],13,h("ffe14d"))
        ov(c,62,0,12); ink(c,h("ffffff"),6,None)
def control(c,x,y,k=1,r=0):
    with en(c,x,y,k,r):
        curva(c,[(-88,-26),(-40,-40),(40,-40),(88,-26),(106,44),(76,60),(42,22),(-42,22),(-76,60),(-106,44)],True,.8); ink(c,h("f4f4fb"),9,(-8,-10)); 
        for s in(-1,1): ov(c,s*32,6,15); ink(c,h("3a3350"),6,None)
        for a,f in((0,"ff5d73"),(1,"58d68d"),(2,"4fb3ff"),(3,"ffd34d")): ov(c,64+13*cos(a*pi/2),-13+13*sin(a*pi/2),6.5); c.set_source_rgba(*h(f)); c.fill()
        tr(c,[(-76,-13),(-52,-13)],9,INK); tr(c,[(-64,-25),(-64,-1)],9,INK)
def estrella(c,x,y,r,f=h("ffd83d"),rot=0,lw=9):
    poli(c,[(x+(r if i%2==0 else r*.46)*sin(i*pi/5+rot),y-(r if i%2==0 else r*.46)*cos(i*pi/5+rot)) for i in range(10)]); ink(c,f,lw,(-r*.1,-r*.12))
# ---------- CHAVO
CAB=h("3a2140"); MECH=h("22d3c5")
def cab_chavo(c,x,y,k=1.,r=0,giro=0,mira=(0,0),ab=1.,lid=0,ira=0,cej=0.,alto=(0,0),bq="sonrisa",bo=.6,lentes=False,diad=True,tizne=0,sudor=0,viento=0,peinado=False,pup=.46,lagrima=0,ojera=0,bw=48):
    with en(c,x,y,k,r):
        d=giro*36
        for s in(-1,1): ov(c,s*142-d*.35,14,30,38); ink(c,PIEL,9); tr(c,[(s*146-d*.35,2),(s*138-d*.35,22)],6,h("b86a4c"))
        curva(c,[(-138,-60),(-100,-128),(0,-150),(100,-128),(138,-60),(140,20),(112,92),(52,134),(0,142),(-52,134),(-112,92),(-140,20)],True,.95); ink(c,PIEL,10,(-16,-18),.15)
        c.set_source_rgba(1,.35,.35,.23); [(ov(c,d+s*92,56,28,18),c.fill()) for s in(-1,1)]
        if ojera: [tr(c,[(d+s*58-28,54),(d+s*58,64),(d+s*58+28,54)],8,h("a0587f",.6)) for s in(-1,1)]
        if lentes:
            for s in(-1,1): curva(c,[(d+s*58-52,-22),(d+s*58,-30),(d+s*58+52,-22),(d+s*58+46,28),(d+s*58,44),(d+s*58-46,28)],True,.8); ink(c,lin(0,-30,0,44,(0,h("2b1b4d")),(1,h("ff5fa2"))),10,None); tr(c,[(d+s*58-24,-12),(d+s*58-34,10)],9,(1,1,1,.75))
            tr(c,[(d-12,-10),(d+12,-10)],12,INK); [tr(c,[(d+s*108,-12),(s*140-d*.3,-4)],11,INK) for s in(-1,1)]
        else: ojos(c,4,58,49,56,mira,ab,lid,ira,pup,dx=d)
        cejas(c,(-70 if not lentes else -52),60,36,cej,17,CAB,d,alto)
        tr(c,[(d*1.35-9,46),(d*1.35+10,54),(d*1.35-4,60)],8,h("a85a40"))
        boca(c,d*1.1,96,bq,bw,bo)
        if tizne:
            for a,b,q in((-80,60,34),(70,-40,30),(96,66,26),(-30,-96,30),(30,110,24)): ov(c,a,b,q*tizne,q*.7*tizne,.5); c.set_source_rgba(.08,.05,.1,.5); c.fill()
        v=viento
        if peinado:
            curva(c,[(-148,8),(-150,-70),(-108,-140),(0,-166),(108,-140),(150,-70),(148,8),(130,-52),(84,-98),(-34,-92),(-104,-78),(-132,-40)],True,.7); ink(c,CAB,10,(-10,-12),.2,.12); [tr(c,[(-40+i*30,-96-i*3),(-70+i*38,-146+i*2)],5,h("6c4a78")) for i in range(5)]; ov(c,-60,-126,30,9,-.3); c.set_source_rgba(1,1,1,.55); c.fill()
        else:
            curva(c,[(-146,14),(-160,-60),(-186-v*8,-112),(-122,-122),(-128-v*20,-196),(-50,-158),(-24-v*30,-232),(34,-168),(92-v*40,-222),(98,-140),(178-v*30,-146),(150,-68),(146,14),(126,-50),(92,-84),(60,-52),(36,-98),(-4,-54),(-34,-100),(-70,-52),(-96,-84),(-128,-44)],True,.38); ink(c,CAB,10,(-12,-14),.2,.12)
            curva(c,[(-24-v*30,-224),(-2,-168),(34,-160),(36,-104),(2,-66),(-22,-104),(-40,-152)],True,.4); ink(c,MECH,6,None)
        if diad:
            tr(c,[(-150,2),(-138,-120),(0,-186),(138,-120),(150,2)],36,INK); tr(c,[(-150,2),(-138,-120),(0,-186),(138,-120),(150,2)],19,h("ff4f9a"))
            for s in(-1,1): rr(c,s*158-27,-36,54,96,24); ink(c,h("2e2550"),10); rr(c,s*166-11,-18,22,60,11); c.set_source_rgba(*h("22d3c5")); c.fill()
            tr(c,[(-158,56),(-140,112),(-92,124)],14,INK); ov(c,-86,124,15,11); ink(c,h("2e2550"),6,None)
        if sudor: 
            for i in range(int(sudor)): gota(c,[-118,122,-150,96][i%4],[-70,-40,40,-104][i%4],.95)
        if lagrima: [lagr(c,d+s*74,50,lagrima*70) for s in(-1,1)]
def camisa_h(c,col,flor,cuello):    # camisa hawaiana recortada al torso actual
    for i,(a,b) in enumerate([(-78,-330),(-30,-280),(-84,-236),(44,-326),(84,-268),(28,-216),(-40,-178),(78,-184)]):
        for j in range(5): ov(c,a+13*cos(j*1.257+i),b+13*sin(j*1.257+i),10); c.set_source_rgba(*flor); c.fill()
        ov(c,a,b,7); c.set_source_rgba(*h("ffd83d")); c.fill()
def chavo(c,x,y,k=1.,ropa="juego",mi=(-130,-200),md=(130,-200),mni="puno",mnd="puno",ai=None,ad=None,pie=(0,0),fase=None,cx=0,cy=0,cr=0,piernas=True,di=1,dd=-1,rot=0,extra=None,torso=True,brazos=True,**cara):
    with en(c,x,y,k,rot):
        cam=dict(juego=h("ff7a2f"),casa=h("2bb7c9"),pijama=h("8d7bff"))[ropa]; pan=dict(juego=h("f7ead0"),casa=h("4a4a78"),pijama=h("8d7bff"))[ropa]
        if piernas:
            for s in(-1,1):
                f=0 if fase is None else sin(fase+(0 if s<0 else pi)); fx,fy=s*52+(f*70 if fase is not None else 0),-26-max(0,(cos(fase+(0 if s<0 else pi)) if fase is not None else 0))*55
                kn,ft=ik((s*42,-170),(fx,fy),80,80,-1 if fase is not None else s*.3); tubo(c,[([(s*42,-170),kn,ft],40)],PIEL if ropa=="juego" else pan); 
                if ropa=="juego": tubo(c,[([(s*42,-172),((s*42+kn[0])/2+2,(-170+kn[1])/2+8)],62)],pan)
                with en(c,ft[0],ft[1]):
                    c.scale(1 if fase is not None else s,1); curva(c,[(-32,-8),(4,-22),(48,2),(50,24),(8,28),(-34,26)],True,.5); ink(c,h("ffffff") if ropa!="pijama" else h("ffd83d"),9,(-6,-8)); tr(c,[(-30,17),(48,16)],6,INK if ropa!="pijama" else h("d99a1e"))
        if torso:
            tubo(c,[([(0,-380),(cx*.4,-430)],58)],PIELM)
            p=[(-104,-376),(-40,-400),(40,-400),(104,-376),(112,-290),(104,-158),(0,-148),(-104,-158),(-112,-290)]
            curva(c,p,True,.7); ink(c,cam,10,(-16,-14)); c.save(); curva(c,p,True,.7); c.clip()
            if ropa=="juego": camisa_h(c,cam,h("fff3f8"),0); poli(c,[(-34,-402),(34,-402),(0,-330)]); c.set_source_rgba(*PIEL); c.fill(); [tr(c,[(s*38,-402),(0,-326)],20,INK) for s in(-1,1)]; [tr(c,[(s*38,-404),(s*3,-330)],11,h("ffc79a")) for s in(-1,1)]; tr(c,[(0,-326),(0,-140)],5,INK)
            elif ropa=="casa": rr(c,-112,-300,224,44,0); c.set_source_rgba(1,1,1,.9); c.fill(); rr(c,-50,-226,100,56,16); c.set_source_rgba(*INK); c.set_line_width(7); c.stroke()
            else: [(estrella(c,a,b,18,h("ffe98a"),.2,0)) for a,b in((-60,-330),(50,-300),(-40,-230),(64,-210),(4,-268))]; tr(c,[(0,-396),(0,-150)],5,INK)
            c.restore(); curva(c,p,True,.7); c.set_line_width(10); c.set_source_rgba(*INK); c.stroke()
        if extra: extra(c)
        if brazos:
            brazo(c,(-96,-352),mi,105,105,di,44,PIEL,cam,.42 if ropa=="juego" else 1.,mni,ai,1)
            brazo(c,(96,-352),md,105,105,dd,44,PIEL,cam,.42 if ropa=="juego" else 1.,mnd,ad,-1)
        cab_chavo(c,cx,-540+cy,1,cr,**cara)
# ---------- MAMA
BATA=h("ff9cc4"); PELO=h("45263a"); LAB=h("e0284f")
def rulo(c,x,y,r,k=1):
    with en(c,x,y,k,r):
        rr(c,-46,-27,92,54,25); ink(c,h("7de0d3"),9,(-6,-9)); [tr(c,[(a,-22),(a+6,0),(a,22)],6,h("2c9a94")) for a in(-22,2,26)]; ov(c,-46,0,11,24); ink(c,h("c9fff6"),7,None)
def cab_mama(c,x,y,k=1.,r=0,giro=0,mira=(0,0),ab=1.,lid=.12,ira=0,cej=.0,alto=(0,0),bq="recta",bo=.6,brillo=None,somb=0,viento=0,vena=0,diad=False,pup=.42,bw=46):
    with en(c,x,y,k,r):
        d=giro*34
        curva(c,[(-150,60),(-170,-30),(-140,-124),(-60,-170),(60,-170),(140,-124),(170,-30),(150,60),(110,110),(-110,110)],True,.9); ink(c,PELO,10,(-12,-12),.2)
        for s in(-1,1): rulo(c,s*(158)-viento*8,-34,s*1.35,.92); rulo(c,s*(150)-viento*8,38,s*1.5,.84)
        for s in(-1,1): ov(c,s*132-d*.35,30,24,32); ink(c,PIELM,9); ov(c,s*138-d*.35-viento*14,84,21); c.set_line_width(19); c.set_source_rgba(*INK); c.stroke_preserve(); c.set_line_width(9); c.set_source_rgba(*h("ffd34d")); c.stroke()
        curva(c,[(-128,-50),(-92,-112),(0,-128),(92,-112),(128,-50),(134,24),(112,86),(58,126),(0,136),(-58,126),(-112,86),(-134,24)],True,.95); ink(c,PIELM,10,(-15,-17),.15)
        c.set_source_rgba(1,.25,.35,.28); [(ov(c,d+s*88,58,28,18),c.fill()) for s in(-1,1)]
        if somb: c.save(); curva(c,[(-128,-50),(-92,-112),(0,-128),(92,-112),(128,-50),(134,24),(112,86),(58,126),(0,136),(-58,126),(-112,86),(-134,24)],True,.95); c.clip(); c.set_source(lin(0,-130,0,80,(0,(.12,0,.2,.85*somb)),(.6,(.12,0,.2,.6*somb)),(1,(.12,0,.2,0)))); c.paint(); c.restore()
        if brillo:
            for s in(-1,1): ov(c,d+s*54,4,90,70); c.set_source(rad(d+s*54,4,90,(0,brillo[:3]+(.75,)),(1,brillo[:3]+(0.,)))); c.fill()
        ojos(c,4,54,44,46,mira,ab,lid,ira,pup,True,d,h("4a2a12"),PIELM,brillo)
        cejas(c,-62,56,38,cej,12,PELO,d,alto)
        tr(c,[(d*1.35-9,40),(d*1.35+11,50),(d*1.35-5,57)],8,h("9c5238")); ov(c,d+60,78,6); c.set_source_rgba(*h("5a2a1e")); c.fill()
        boca(c,d*1.1,92,bq,bw,bo,LAB)
        curva(c,[(-140,-6),(-146,-84),(-90,-150),(0,-168),(90,-150),(146,-84),(140,-6),(112,-70),(50,-104),(0,-96),(-50,-104),(-112,-70)],True,.8); ink(c,PELO,10,None,.2,.12)
        for a,b,q in((-92,-134,-.55),(92,-134,.55),(0,-162,0)): rulo(c,a-viento*6,b,q,1.05)
        if vena: 
            with en(c,96,-78,.9*vena): [tr(c,q,11,h("e0284f")) for q in([(-20,-6),(-6,-6),(-6,-20)],[(6,-20),(6,-6),(20,-6)],[(20,6),(6,6),(6,20)],[(-6,20),(-6,6),(-20,6)])]
        if diad:
            tr(c,[(-150,2),(-150,-130),(0,-214),(150,-130),(150,2)],36,INK); tr(c,[(-150,2),(-150,-130),(0,-214),(150,-130),(150,2)],19,h("ff4f9a"))
            for s in(-1,1): rr(c,s*156-27,-36,54,96,24); ink(c,h("2e2550"),10); rr(c,s*164-11,-18,22,60,11); c.set_source_rgba(*h("22d3c5")); c.fill()
def pie_mama(c,x,y,r=0,ch=True,de=1):
    with en(c,x,y,1,r):
        if ch: rr(c,-38,16,92,17,8); ink(c,h("ff4f9a"),8,None)
        curva(c,[(-28,-18),(12,-20),(46,0),(48,18),(-30,18)],True,.7); ink(c,PIELM,8,(-5,-6)); [tr(c,[(36-i*9,4),(34-i*9,14)],4,INK) for i in range(2)]
        if ch: tr(c,[(2,14),(14,-14),(26,14)],20,INK); tr(c,[(2,14),(14,-14),(26,14)],10,h("ffe14d"))
def mama(c,x,y,k=1.,mi=(-150,-290),md=(150,-290),mni="puno",mnd="puno",ai=None,ad=None,di=1,dd=-1,corre=None,lado=False,cx=0,cy=0,cr=0,rot=0,vuelo=0,ch=None,desc=False,extra=None,fl=(1,-1),piernas=True,mandil=False,**cara):
    with en(c,x,y,k,rot):
        if piernas:
            for s in(-1,1):
                if corre is None: P=(s*48,-30); K=None
                elif lado: a=corre+(0 if s<0 else pi); P=(cos(a)*135,-32-max(0,-sin(a))*110)
                else: a=corre+(0 if s<0 else pi); P=(s*56,-30-max(0,sin(a))*150)
                kn,ft=ik((s*(20 if lado else 44),-210),P,100,100,-1 if lado else s*.35)
                if corre is not None and not lado and sin(a)>.1: kn=(s*70,(-210+ft[1])/2-6)
                tubo(c,[([(s*(20 if lado else 44),-210),kn,ft],36)],PIELM)
                with en(c,ft[0],ft[1],1,0): 
                    c.scale(1 if lado else s,1); pie_mama(c,0,0,(.5*max(0,-sin(a)) if corre is not None and lado else 0),not(desc and s>0))
        tubo(c,[([(0,-440),(cx*.4,-480)],54)],PIELM)
        v=vuelo; n=11; hem=[(170-34*i-(v*70 if lado else 0)*(1),-104+(12 if i%2 else -6)+(0 if lado else 0)-v*abs(5-i)*(7 if not lado else 0)-(v*46*(i/10) if lado else 0)) for i in range(n)]
        p=[(-104,-442),(-44,-466),(44,-466),(104,-442),(116,-370),(110,-318),(140,-220)]+hem+[(-140-(v*60 if lado else 0),-220),(-110,-318),(-116,-370)]
        curva(c,p,True,.6); ink(c,BATA,10,(-18,-14)); c.save(); curva(c,p,True,.6); c.clip()
        for i,(a,b) in enumerate([(-74,-392),(70,-380),(-92,-272),(-34,-206),(58,-262),(110,-196),(6,-150),(-108,-162),(76,-130)]):
            for j in range(5): ov(c,a+14*cos(j*1.257+i),b+14*sin(j*1.257+i),10.5); c.set_source_rgba(1,1,1,.95); c.fill()
            ov(c,a,b,7.5); c.set_source_rgba(*h("ffd34d")); c.fill()
        tr(c,[(6,-330),(16,-200),(10,-90)],6,h("b84a7c"))
        poli(c,[(-40,-474),(40,-474),(4,-372)]); c.set_source_rgba(*PIELM); c.fill()
        for s in(-1,1): tr(c,[(s*52,-470),(s*30,-410),(4,-352)],34,INK); tr(c,[(s*52,-470),(s*30,-410),(4,-352)],19,h("fff0f6"))
        c.restore(); curva(c,p,True,.6); c.set_line_width(10); c.set_source_rgba(*INK); c.stroke()
        tubo(c,[([(-108,-326),(0,-314),(108,-326)],24)],h("ff5f9e"),8); tubo(c,[([(6,-316),(28-v*20,-256)],15),([(-2,-316),(-22-v*30,-262)],15)],h("ff5f9e"),7); ov(c,2,-316,18,16); ink(c,h("ff5f9e"),8,None)
        if extra: extra(c)
        b1=brazo(c,(-98,-418),mi,112,112,di,50,PIELM,BATA,.92,mni,ai,fl[0],1.05,h("fff0f6"))
        if ch=="i": chancla(c,b1[0][0]+cos(b1[1]-.5)*66,b1[0][1]+sin(b1[1]-.5)*66,b1[1]-.5,.92); mano(c,b1[0][0],b1[0][1],b1[1],"puno",PIELM,1.05,fl[0])
        b2=brazo(c,(98,-418),md,112,112,dd,50,PIELM,BATA,.92,mnd,ad,fl[1],1.05,h("fff0f6"))
        if ch=="d": chancla(c,b2[0][0]+cos(b2[1]+.3)*74,b2[0][1]+sin(b2[1]+.3)*74,b2[1]+.3,1.); mano(c,b2[0][0],b2[0][1],b2[1],"puno",PIELM,1.05,fl[1])
        cab_mama(c,cx,-592+cy,1,cr,**cara)
# ---------- POLICIA
PV=[dict(p=h("c98a5e"),b="recto",r=1.),dict(p=h("8a573a"),b=None,r=.94),dict(p=h("eab58c"),b="gordo",r=1.08)]
def cab_poli(c,x,y,k=1,r=0,v=0,giro=0,mira=(0,0),ab=1.,lid=.0,ira=0,cej=0.,bq="recta",bo=.6,lagrima=0,mole=0,alto=(0,0),pup=.42,frio=0):
    V=PV[v]; pl=V["p"] if not frio else mz(V["p"],h("9adfff"),.55*frio)
    with en(c,x,y,k,r):
        d=giro*32
        for s in(-1,1): ov(c,s*126*V["r"]-d*.35,20,24,30); ink(c,pl,9)
        q=V["r"]; curva(c,[(-120*q,-60),(-80*q,-110),(0,-122),(80*q,-110),(120*q,-60),(128*q,24),(110*q,96),(54*q,132),(0,138),(-54*q,132),(-110*q,96),(-128*q,24)],True,.9); ink(c,pl,10,(-14,-16),.15)
        ojos(c,0,50,42,46,mira,ab,lid,ira,pup,dx=d,piel=pl); cejas(c,-58,52,34,cej,17,h("2a1a22"),d,alto)
        tr(c,[(d*1.3-12,38),(d*1.3+14,50),(d*1.3-6,58)],9,mz(pl,INK,.5)); boca(c,d*1.1,98,bq,42,bo)
        if V["b"]=="recto": curva(c,[(d-52,82),(d-26,62),(d,70),(d+26,62),(d+52,82),(d+24,82),(d,80),(d-24,82)],True,.8); ink(c,h("2a1a22"),6,None)
        if V["b"]=="gordo": curva(c,[(d-66,92),(d-40,60),(d,70),(d+40,60),(d+66,92),(d+30,86),(d,84),(d-30,86)],True,.8); ink(c,h("8a4a22"),6,None)
        if mole: [(ov(c,d+a,b,w,w*.8),c.set_source_rgba(*h("6b2c12")),c.fill()) for a,b,w in((-40,112,11),(36,118,14),(58,96,8),(-58,92,7))]
        if lagrima: [lagr(c,d+s*66,40,lagrima*64) for s in(-1,1)]
        curva(c,[(-134*q,-62),(-150*q,-150),(-70*q,-196),(0,-204),(70*q,-196),(150*q,-150),(134*q,-62)],True,.6); ink(c,h("27408f"),10,(-12,-14),.2)
        curva(c,[(-138*q,-68),(0,-92),(138*q,-68),(126*q,-34),(0,-56),(-126*q,-34)],True,.7); ink(c,h("14204f"),9,None); tr(c,[(-70*q,-68),(0,-78),(70*q,-68)],6,(1,1,1,.3))
        estrella(c,0,-136,32,h("ffd34d"),0,7)
def poli_c(c,x,y,k=1.,v=0,mi=(-110,-200),md=(110,-200),mni="puno",mnd="puno",ai=None,ad=None,di=1,dd=-1,cx=0,cy=0,cr=0,piernas=True,extra=None,rot=0,**cara):
    V=PV[v]
    with en(c,x,y,k,rot):
        q=V["r"]
        if piernas:
            for s in(-1,1): tubo(c,[([(s*46,-190),(s*48,-34)],56)],h("1d2a66")); c.save(); c.translate(s*48,0); c.scale(s,1); curva(c,[(-34,-36),(10,-44),(56,-14),(54,0),(-34,0)],True,.5); ink(c,h("2b2436"),8,None); c.restore()
        p=[(-106*q,-392),(-40,-414),(40,-414),(106*q,-392),(118*q,-290),(110*q,-176),(0,-166),(-110*q,-176),(-118*q,-290)]
        curva(c,p,True,.7); ink(c,h("3b62d6"),10,(-16,-14)); poli(c,[(-16,-404),(16,-404),(20,-290),(0,-262),(-20,-290)]); ink(c,h("14204f"),7,None); estrella(c,62,-336,25,h("ffd34d"),0,6)
        rr(c,-112*q,-206,224*q,34,8); ink(c,h("17131f"),8,None); rr(c,-20,-208,40,38,6); ink(c,h("ffd34d"),6,None)
        if extra: extra(c)
        brazo(c,(-100*q,-368),mi,102,102,di,46,V["p"],h("3b62d6"),.5,mni,ai,1); brazo(c,(100*q,-368),md,102,102,dd,46,V["p"],h("3b62d6"),.5,mnd,ad,-1)
        cab_poli(c,cx,-528+cy,1,cr,v,**cara)
def lienzo(w=W,hh=H,f=C.FORMAT_RGB24):
    s=C.ImageSurface(f,w,hh); c=C.Context(s); c.set_antialias(C.ANTIALIAS_GOOD); return s,c
