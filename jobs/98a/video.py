# 98a "Cinco minutos mas": historia animada. Cada toma es una funcion (c, u=segundos en la toma, d=duracion, T=tiempo global)
from esc import *
import json, soundfile as sf, subprocess, sys
J=json.load(open("t.json")); P=J["w"]; MA={k:(a,b) for k,a,b in J["mama"]}; FIN=J["fin"]+.34
def env_(f):
    x,sr=sf.read(f); x=x.astype(np.float32); n=sr//30; m=len(x)//n; e=np.sqrt((x[:m*n].reshape(m,n)**2).mean(1)); return np.clip(np.convolve(e,[.25,.5,.25],"same")/.17,0,1)
VN,VM=env_("voz_n.wav"),env_("voz_m.wav")
def lab(T,q="n"): v=VN if q=="n" else VM; i=int(T*30); return float(v[i]) if i<len(v) else 0.
def tw(p,n=0): r=[b for b,x in P if x.lower().strip("¡!¿?.,:").startswith(p)]; return r[n]
def tip(T,d=.06): return max(0,1-T/d)
def temblor(c,T,a): c.translate(a*sin(T*61),a*cos(T*47))
def cam(c,k,x=540,y=900,r=0): c.translate(540,960); c.rotate(r); c.scale(k,k); c.translate(-x,-y)
def texto(c,s,x,y,tam,f=(1,1,1,1),k=1,r=0,lw=.2,fnt="Anton"):
    with en(c,x,y,k,r):
        c.select_font_face(fnt); c.set_font_size(tam); e=c.text_extents(s); 
        c.move_to(-e[2]/2-e[0],tam*.38); c.text_path(s); p=c.copy_path(); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(tam*lw); c.set_source_rgba(*INK); c.stroke(); c.translate(0,tam*.05); c.append_path(p); c.set_line_width(tam*lw); c.stroke(); c.translate(0,-tam*.05); c.append_path(p); c.set_source_rgba(*f); c.fill()
def ficha(c,s,x,y,tam=54,f=h("ffd83d"),k=1,r=0):
    with en(c,x,y,k,r):
        c.select_font_face("Anton"); c.set_font_size(tam); e=c.text_extents(s); w=e[2]+56; rr(c,-w/2,-tam*.75,w,tam*1.5,18); ink(c,f,9,(0,-8)); c.move_to(-e[2]/2-e[0],tam*.38); c.set_source_rgba(*INK); c.show_text(s); c.new_path()
def globo(c,s,x,y,w,hh,px,py,k=1,tam=112):
    with en(c,x,y,k):
        poli(c,[(px-46,hh*.3),(px+52,hh*.3),(px-10,py)]); c.set_source_rgba(*INK); c.set_line_width(22); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke(); rr(c,-w/2,-hh/2,w,hh,60); ink(c,(1,1,1,1),11,None); poli(c,[(px-46,hh*.3),(px+52,hh*.3),(px-10,py)]); c.set_source_rgba(1,1,1,1); c.fill()
        c.select_font_face("Anton"); c.set_font_size(tam); L=s.split("|")
        for i,l in enumerate(L): e=c.text_extents(l); c.move_to(-e[2]/2-e[0],tam*.38+(i-(len(L)-1)/2)*tam*1.12); c.set_source_rgba(*INK); c.show_text(l)
        c.new_path()
def hud(c,n,u=9,t=0,par=0): stars(c,n,u,250,1000,par); mapa(c,150,300,92,t)
def brillo(c,x,y,r,t):
    if 0<t<1:
        q=r*sin(t*pi); [tr(c,[(x-q*cos(a),y-q*sin(a)),(x+q*cos(a),y+q*sin(a))],l,(1,1,1,.95),cur=False) for a,l in((t,16),(t+pi/2,16))]; ov(c,x,y,q*.7); c.set_source(rad(x,y,q*.7+1,(0,(1,1,1,.9)),(1,(1,1,1,0)))); c.fill()
def rojo_azul(c,T,a=.2): c.set_source_rgba(*(h("ff2b4e",a) if int(T*7)%2 else h("2f7bff",a))); c.paint()
# ---------------- tomas
def t_cuarto(c,u,d,T):
    p=max(0,1-u/.28); temblor(c,T,14*p); cam(c,1.0+.10*p**2+.05*ss(u,0,d),530,960); fondo(c,"cuarto"); c.set_source_rgba(.1,0,.25,.28); c.paint()
    mama(c,735,2060+6*sin(T*4),1.86,mi=(-125,-300),md=(125,-300),bq="recta",ira=.65,cej=.6,lid=.24,mira=(-.8,.6),vena=.9+.2*sin(T*9),somb=.22,cy=4*sin(T*4),cr=.03*sin(T*5))
    o=lab(T); chavo(c,265,1880+9*abs(sin(T*9)),1.2,"casa",mi=(-58,-262+6*sin(T*23)),md=(58,-262+6*cos(T*21)),bq="habla",bo=o,cej=-.35,mira=(.1,-.2),cr=-.05+.10*sin(T*9)); control(c,265,1880-1.2*268,1.05,.08*sin(T*20)); globo(c,"¡5 MINUTOS|MÁS!",372,420,580,290,-110,590,1+.02*sin(T*8),116)
def t_ojo(c,u,d,T):
    fondo(c,"rojo"); lineas(c,T,18,(1,1,1,.4)); q=ss(u,0,d); temblor(c,T,3+9*q); t=1 if int(T*14)%3==0 else 0
    cab_mama(c,560,1090,2.75+.55*q,.02*sin(T*40),bq="recta",ira=.7+.15*q,cej=.7+.2*q,lid=.22+.06*t,mira=(-.55*(1-q),.5*(1-q)),vena=1.1+.25*sin(T*24),somb=.3+.3*q)
    globo(c,"¡5 MINUTOS|MÁS!",400,400,700,310,-150,330,1.0-.3*tip(u,.12)+.02*sin(T*30),132)
def tele(c,x,y,w,hh,escena,t=0):
    rr(c,x-26,y-26,w+52,hh+52,26); ink(c,h("241b3a"),13,(-8,-10)); rr(c,x+w/2-80,y+hh+26,160,46,8); ink(c,h("241b3a"),11,None); c.save(); rr(c,x,y,w,hh,12); c.clip(); escena(c); c.restore(); rr(c,x,y,w,hh,12); c.set_line_width(8); c.set_source_rgba(*INK); c.stroke()
def t_mete(c,u,d,T):
    z=ss(u,d*.62,d*.95); cam(c,1+.25*z,540,960-140*z); fondo(c,"cuarto"); X,Y,Wt,Ht=90,420,900,620; e=cl((u-.30)/.5); dentro=u>.98
    def esc(c):
        with en(c,X-90,Y-470,1): c.set_source_surface(bg("calle"),0,0); c.paint(); calle_mov(c,T*.2)
        if not dentro:
            for i in range(5): q=((u*1.8+i/5)%1); ov(c,540,860,460*q,300*q); c.set_line_width(26*(1-q)+4); c.set_source_rgba(*h("8ffff4" if i%2 else "ff7ad9",.85*(1-q))); c.stroke()
        else:
            v=u-.98; y=Y+Ht-20-260*max(0,1-v/.22)**2; mama(c,540,y,.68*(1+.0*v),mi=(-125,-300),md=(125,-300),bq="recta",ira=.7,cej=.65,lid=.25,vuelo=max(0,.6-v*2)); 
            if v<.5: humo(c,400,Y+Ht-10,50,v*1.8); humo(c,690,Y+Ht-10,50,v*1.8,seed=2)
    tele(c,X,Y,Wt,Ht,esc); 
    if u<.98:
        q=cl(u/.93); e=q**1.5; x=1230+(540-1230)*ss(q,0,.75); y=1500-760*sin(min(1,q*1.05)*pi*.62)+60*q; k=1.25*(1-e)+.10
        with en(c,x,y+100*e,k,-1.3*ss(q,.0,.45)-7*max(0,q-.45)): mama(c,0,330,1,mi=(-170,-580+20*sin(T*30)),md=(130,-620),mni="abre",mnd="abre",bq="grito",bo=.7,ira=.8,cej=.7,corre=T*30,vuelo=.7)
    fr=dict(bq="grito",bo=.75) if u>.2 else dict(bq="o")
    chavo(c,250,1990,1.25,"casa",mi=(-150,-470+12*sin(T*30)),md=(150,-470+12*cos(T*30)),mni="abre",mnd="abre",ai=-1.9,ad=-1.2,cej=-.7,mira=(.35,-.8),giro=.35,pup=.34,alto=(16,16),**fr)
    if u<.8: q=u/.8; control(c,470+260*q,1560-420*sin(q*pi),1.1,q*7)
def t_maneja(c,u,d,T):
    cam(c,1.0+.05*u,540,1000); fondo(c,"calle"); palmas_mov(c,T*.55); calle_mov(c,T*1.4); b=5*abs(sin(T*9))
    auto_frente(c,540,1560-b,1.62,cond=lambda c:chavo(c,0,-60,.62,piernas=False,diad=False,lentes=True,bq="risa",viento=.5+.3*sin(T*13),cr=.12*sin(T*8.5),cej=-.2))
    for i in range(3): q=(u*.8+i/3)%1; texto(c,"♪",790+90*sin(q*6+i),760-330*q,110,h("ffd83d",1-q),1,.2*sin(q*8),.16,"DejaVu Sans")
    hud(c,0,t=T)
def t_retro(c,u,d,T):
    q=ss(u,.15,d); cam(c,1.0+.09*q,540,900); 
    with en(c,-324,-520,1.6): fondo(c,"calle")
    palmas_mov(c,T*.6); c.set_source_rgba(.1,0,.25,.3); c.paint(); tr(c,[(540,-40),(540,460)],60,INK); tr(c,[(540,-40),(540,460)],38,h("4a3f63"))
    rr(c,56,400,968,560,120); ink(c,h("2e2550"),14,(-8,-12)); c.save(); rr(c,96,440,888,480,86); c.clip()
    with en(c,0,-190): fondo(c,"calle"); calle_mov(c,-T*1.4); k=.16+.95*q**2.2; ph=T*30; mama(c,540+20*sin(T*8),HZ+70+440*q**2,k,corre=ph,mi=(-150,-330+90*sin(ph)),md=(150,-330-90*sin(ph)),bq="dientes",ira=.8,cej=.75,lid=.2,vuelo=.5)
    poli(c,[(150,430),(300,430),(120,930),(-40,930)]); c.set_source_rgba(1,1,1,.16); c.fill(); c.restore(); rr(c,96,440,888,480,86); c.set_line_width(10); c.set_source_rgba(*INK); c.stroke()
    s=ss(u,d*.35,d*.5); g=dict(lentes=True) if s<.5 else dict(mira=(0,-.95),pup=.30,alto=(20,20),sudor=2)
    chavo(c,540,2560-30*s,2.15,"juego",mi=(-150,-330),md=(150,-330),diad=False,bq="sonrisa" if s<.5 else "tiembla",cej=-.7*s,viento=.6+.3*sin(T*12),**g)
def lateral(c,T,v=1700):
    fondo(c,"cielo"); tira(c,"lejos",T*v*.25); tira(c,"cerca",T*v*.62); piso_lado(c,T*v)
def t_bata(c,u,d,T):
    fondo(c,"calle"); palmas_mov(c,T*.9); calle_mov(c,T*2); ph=T*32; mama(c,540,2050,2.0-.25*tip(u,.16),corre=ph,mi=(-150,-330+90*sin(ph)),md=(150,-330-90*sin(ph)),bq="dientes",ira=.85,cej=.8,lid=.2,vuelo=.7,cy=8*sin(ph*2)); lineas(c,T)
def t_corre(c,u,d,T):
    lateral(c,T,2600); ph=T*34; c.save(); cam(c,1.0,540,960)
    for g in(.35,.18): c.push_group(); mama(c,560-g*230,1800,1.72,corre=ph-g*6,lado=True,rot=.16,giro=1,mi=(90,-330),md=(-130,-360),bq="dientes",ira=.8,cej=.8,vuelo=1); c.pop_group_to_source(); c.paint_with_alpha(.22)
    mama(c,560,1800,1.72,corre=ph,lado=True,rot=.16,giro=1,mi=(120*sin(ph),-330-60*cos(ph)),md=(-120*sin(ph),-340+60*cos(ph)),bq="dientes",ira=.8,cej=.8,lid=.2,vuelo=1,viento=1); [humo(c,230-i*130,1770,60+20*i,((T*4+i/3)%1),h("ffe9d6"),5,i) for i in range(3)]; c.restore()
    for i in range(9): R=random.Random(int(T*20)*9+i); y=300+R.random()*1200; tr(c,[(R.random()*700,y),(R.random()*700+380,y)],8,(1,1,1,.5),cur=False)
def t_180(c,u,d,T):
    lateral(c,T,2300); q=ss(u,0,d); auto_lado(c,820+260*ss(u,.1,d*1.3)-60,1590,1.05,giro=T*30,techo=False,cond=lambda c:chavo(c,-10,-70,.74,piernas=False,diad=False,bq="grito",cej=-.7,mira=(-.9,0),giro=-1,viento=1.3,mi=(110,-230),md=(140,-240)))
    x=-20+420*q; ph=T*36; mama(c,x,1720,1.12,corre=ph,lado=True,rot=.2,giro=1,mi=(120*sin(ph),-330-60*cos(ph)),md=(-120*sin(ph),-340+60*cos(ph)),bq="grito",bo=.7,ira=.85,cej=.8,lid=.2,vuelo=1,viento=1); [humo(c,x-170-i*110,1690,40+16*i,((T*4+i/3)%1),h("ffe9d6"),5,i) for i in range(3)]
    n=int(120+60*ss(u,0,.55)); k=pop(u,.16)
    with en(c,540,560,k*(1+.06*(sin(T*30) if n>=180 else 0))): rr(c,-330,-150,660,300,34); ink(c,h("17131f"),14,None); rr(c,-306,-126,612,252,20); c.set_line_width(7); c.set_source_rgba(*h("ffb21f")); c.stroke(); texto(c,f"{n}",-70,0,230,h("ff4438" if n>=180 else "ffb21f"),lw=.06); texto(c,"KM/H",205,40,84,h("ffb21f"),lw=.06)
def t_pisa(c,u,d,T):
    temblor(c,T,7); cam(c,1.06,540,980); fondo(c,"calle"); palmas_mov(c,T*1.3); calle_mov(c,T*3); ph=T*34; q=ss(u,0,d)
    mama(c,770-60*q,1390+100*q,.86+.42*q,corre=ph,mi=(-150,-330+90*sin(ph)),md=(150,-330-90*sin(ph)),bq="grito",bo=.8,ira=.85,cej=.8,lid=.2,vuelo=.6)
    auto_frente(c,440,1660,1.5,r=.03*sin(T*20),cond=lambda c:chavo(c,0,-60,.64,piernas=False,diad=False,bq="grito",bo=.8,cej=-.8,pup=.3,mira=(.6,-.3),giro=.35,viento=1.2+.4*sin(T*21),sudor=3)); lineas(c,T,20); hud(c,0,t=T)
def t_quita(c,u,d,T):
    fondo(c,"rojo"); lineas(c,T,18,(1,1,1,.4)); q=ss(u,.1,.5); 
    if u<d*.62:
        cam(c,1+.12*ss(u,0,d),540,1000); mama(c,470,2080,1.9,mi=(-125,-300),md=(150+60*q,-430-330*q),ch="d",ad=-.9,desc=True,bq="recta" if u<.35 else "dientes",ira=.75,cej=.75,lid=.28,mira=(0,0),somb=.35*q,vena=1); brillo(c,880,560,210,(u-.5)/.4)
    else: v=u-d*.62; k=pop(v,.14); temblor(c,T,5); chancla(c,540,900,-.55+.06*sin(T*9),4.6*k); brillo(c,800,640,260,v/.4)
VC=.44
def t_adios(c,u,d,T):
    lateral(c,T,1500 if u<VC else 300); q=cl(u/VC); X=720
    if u<VC: auto_lado(c,X,1590,1.25,giro=T*30,techo=False,cond=lambda c:chavo(c,-10,-70,.74,piernas=False,diad=False,bq="grito",cej=-.7,mira=(-.9,0),giro=-1,viento=1.3)); ch=ss(q,0,1)*.4+.6*q; [chancla(c,60+(ch-g)*600,760+(ch-g)*560,(T-g*.3)*26,2.5) for g in(0,)]; [tr(c,[(60+ch*600-260-i*20,700+ch*560-220+i*70),(60+ch*600-60,760+ch*560-60+i*50)],12,(1,1,1,.8),cur=False) for i in range(3)]
    else:
        v=u-VC; temblor(c,T,26*max(0,1-v/.5)); explo(c,X-60,1400,760*min(1,.45+v*3.2)*(1-.25*ss(v,.3,.8)),T)
        for i in range(8): a=-pi*(.08+.84*i/7); r=1500*v; x,y=X-60+r*cos(a),1400+r*sin(a)*1.1+1100*v*v; 
        [ (lambda x,y,i:(ov(c,x,y,58),ink(c,h("221a30"),10,None),ov(c,x,y,28),ink(c,h("e9e6f5"),7,None)) if i%3==0 else (rr(c,x-60,y-26,120,52,14),ink(c,h("ff4f9a"),10,None)))(X-60+1500*v*cos(-pi*(.08+.84*i/7)),1400+1500*v*sin(-pi*(.08+.84*i/7))+1100*v*v,i) for i in range(8)]
        chavo(c,520-140*v,1160-760*v+420*v*v,1.15,"juego",rot=-v*5,mi=(-190,-470),md=(190,-470),mni="abre",mnd="abre",diad=False,bq="grito",bo=1,cej=-.8,pup=.28,tizne=1,viento=1)
def t_callejon(c,u,d,T):
    cam(c,1.02+.08*ss(u,0,d),560,1000); q=ss(u,0,.35); s=ss(u,d*.55,d*.7); cam(c,1+.30*ss(u,d*.55,d*.64),590,1010); fondo(c,"callejon")
    chavo(c,600,1700+140*(1-q),1.5,"juego",mi=(-120,-260),md=(100,-330+6*sin(T*10)),mnd="puno",diad=False,bq="triste" if s<.5 else "dientes",cej=-.55+.95*s,mira=(-.8*cos(u*2.2) if s<.5 else 0,.1),lid=.05+.22*s,ira=.4*s,tizne=1,viento=.2,cr=.03*sin(T*3))
    rr(c,120,1390,840,560,26); ink(c,h("2f8f6b"),14,(-14,-18)); [tr(c,[(200+i*140,1450),(200+i*140,1920)],12,h("1f6a4e")) for i in range(6)]; rr(c,90,1340,900,90,20); ink(c,h("3fb58a"),13,(-6,-12)); [humo(c,430+i*160,690-120*((T*.6+i/3)%1),26,((T*.6+i/3)%1),h("5b4a78",.9),4,i) for i in range(3)]
def t_tel(c,u,d,T):
    fondo(c,"callejon"); c.set_source_rgba(.05,0,.2,.35); c.paint(); chavo(c,540,2440,2.3,"juego",diad=False,tizne=1,bq="dientes",cej=.55,ira=.45,lid=.25,mira=(0,.75),brazos=False,cr=.03*sin(T*8))
    with en(c,540,1330+500*(1-pop(u,.2)),1.28,-.05+.02*sin(T*26)):
        rr(c,-190,-330,380,700,50); ink(c,h("241b3a"),14,(-8,-10)); rr(c,-164,-300,328,640,30); c.set_source_rgba(*h("f6f7ff")); c.fill(); poli_c(c,0,330,.62,0,cej=.2,ira=.2,bq="recta"); rr(c,-164,-300,328,130,30); c.set_source_rgba(*h("2f7bff")); c.fill(); texto(c,"911",0,-232,96,lw=.1)
        ov(c,0,276,48+5*sin(T*18)); ink(c,h("2ecc71"),10,None)
        for s in(-1,1): tubo(c,[([(s*250,300),(s*184,250-0)],62),([(s*250,170),(s*186,140)],54),([(s*250,60),(s*186,40)],52)],PIEL)
def t_5est(c,u,d,T):
    fondo(c,"plaza"); n=min(5,int(u/(.13))+1); rojo_azul(c,T,.12*(n>4)); mama(c,540,1760,1.42,mi=(-125,-300),md=(125,-300),bq="recta",cej=.3,mira=(0,-.95),lid=.05,cr=.02*sin(T*3))
    for i in range(5):
        v=u-i*.13
        if v>0: estrella(c,540+(i-2)*196,430+36*abs(i-2)-0,92*(1.7-.7*pop(v,.14)) if v<.14 else 92+4*sin(T*10+i),h("ffd83d"),0,13)
def t_20pat(c,u,d,T):
    temblor(c,T,4); fondo(c,"plaza"); rojo_azul(c,T,.12); R=random.Random(1)
    for f in range(5):
        k=.46+.17*f; y=1235+f*f*32+f*52
        for i in range(4): x=540+(i-1.5)*(480*k*1.02)+(60 if f%2 else -60); e=pop(u-f*.07-.02*i,.2); auto_frente(c,x,y+500*(1-e),k,pol=True,t=T+i*.09+f*.05,placa="POLI")
def t_heli(c,u,d,T):
    fondo(c,"plaza"); c.set_source_rgba(.03,0,.15,.4); c.paint(); x=1200-650*ss(u,0,.4)+30*sin(T*3); poli(c,[(x+60,560),(x+120,560),(870,1800),(210,1800)]); c.set_source(lin(0,560,0,1800,(0,h("fff6c2",.85)),(1,h("fff6c2",.28)))); c.fill(); ov(c,540,1790,340,64); c.set_source_rgba(*h("fff6c2",.65)); c.fill()
    mama(c,540,1790,1.0,mi=(-125,-300),md=(30,-640),mnd="abre",ad=-2.6,bq="recta",ab=.6,cej=.5,mira=(0,-.6),vuelo=.5+.2*sin(T*20)); heli(c,x,430,1.45,T); stars(c,5,9,170,1000,1)
def cerco(c,T):
    for s in(-1,1):
        for i in range(2): auto_frente(c,540+s*(390+130*i),1330+90*i,.72+.12*i,pol=True,t=T+i*.1+(s>0)*.07,placa="POLI")
def t_vio(c,u,d,T):
    q=ss(u,.1,d); cam(c,1.0+.55*q**1.6,540,960-60*q); fondo(c,"plaza"); rojo_azul(c,T,.15); cerco(c,T); ov(c,540,1650,330,60); c.set_source_rgba(*h("fff6c2",.6)); c.fill()
    mama(c,540,1650,1.22,mi=(-125,-300),md=(125,-300),bq="recta",ira=.5,cej=.45,lid=.3,mira=(.9*sin(u*5) if u<d*.6 else 0,0))
    for s,v in((-1,0),(1,2)): poli_c(c,540+s*400,1880,1.12,v,mi=(130 if s<0 else -90,-330),md=(170 if s<0 else -60,-320),bq="grito",bo=.4+.3*abs(sin(T*12)),cej=.4,mira=(s*-.8,0),giro=-s*.9)
def t_comieron(c,u,d,T):
    s=ss(u,0,.18); c.set_source(rad(540,850,1300,(0,h("ffe3ef")),(1,h("ff9cc4")))); c.paint(); [ (lambda a:(poli(c,[(540,850),(540+1700*cos(a),850+1700*sin(a)),(540+1700*cos(a+.14),850+1700*sin(a+.14))]),c.set_source_rgba(1,1,1,.32),c.fill()))(i*2*pi/22+T*.15) for i in range(22)]
    for i in range(6): q=(u*.5+i/6)%1; x=120+i*168+20*sin(T*3+i); y=1500-1200*q; k=.5+.5*sin(q*pi); curva(c,[(x,y+40*k),(x-46*k,y-8*k),(x-24*k,y-42*k),(x,y-20*k),(x+24*k,y-42*k),(x+46*k,y-8*k)],True,.5); c.set_source_rgba(*h("ff4f7f",.75*sin(q*pi))); c.fill()
    o=lab(T,"m"); cam(c,1+.05*ss(u,0,d),540,960); mama(c,540,2330,2.35,mi=(-46,-330),md=(46,-330),mni="abre",mnd="abre",ai=-1.25,ad=-1.9,bq="habla" if o>.06 else "sonrisa",bo=o,cej=-.45,alto=(8,8),lid=.0,mira=(0,.1),pup=.6,cr=.1*sin(u*2.6),cx=8*sin(u*2.6))
def t_nadie(c,u,d,T):
    cam(c,1.05+.07*ss(u,0,d),540,1000); fondo(c,"plaza"); auto_frente(c,540,1330,1.0,pol=True,t=T,placa="POLI"); l=ss(u,.25,d)
    for x,v,k in((210,1,1.45),(880,2,1.4),(545,0,1.62)): poli_c(c,x,1840 if v else 1910,k,v,mi=(-34,-230),md=(34,-230),mni="abre",mnd="abre",ai=.6,ad=2.5,bq="tiembla" if v!=1 else "triste",cej=-.8,mira=(0,.45),pup=.55,lagrima=l if v!=1 else l*.6,cy=5*sin(T*(17+v)),cr=.03*sin(T*2+v))
def olla(c,x,y,k,T):
    with en(c,x,y,k):
        [ov(c,-60+i*60+14*sin(T*3+i),-180-60*((T*.7+i/3)%1),22+24*((T*.7+i/3)%1)) or c.set_source_rgba(1,1,1,.4*(1-((T*.7+i/3)%1))) or c.fill() for i in range(3)]
        rr(c,-150,-130,300,170,34); ink(c,h("3b7be0"),12,(-14,-16),.17,.25); [ (ov(c,a,b,9),c.set_source_rgba(1,1,1,.8),c.fill()) for a,b in((-90,-60),(-30,-20),(40,-70),(96,-10),(-60,10),(10,10))]; ov(c,0,-130,158,34); ink(c,h("5a2412"),11,None); ov(c,-20,-134,90,14); c.set_source_rgba(*h("a8502a")); c.fill(); [ (ov(c,s*172,-70,26),c.set_line_width(16),c.set_source_rgba(*INK),c.stroke()) for s in(-1,1)]
def plato(c,x,y,k):
    with en(c,x,y,k): ov(c,0,0,96,28); ink(c,(1,1,1,1),9,None); curva(c,[(-62,-6),(-40,-44),(10,-54),(52,-34),(62,-4)],True,.5); ink(c,h("7a3216"),8,None); [ (ov(c,a,b,5,3),c.set_source_rgba(*h("ffe9b0")),c.fill()) for a,b in((-30,-28),(-6,-40),(22,-32),(40,-20),(4,-20))]
def t_mole(c,u,d,T):
    cam(c,1.02+.04*ss(u,0,d),540,980); fondo(c,"plaza_t"); auto_frente(c,150,1300,.7,pol=True,t=T,placa="POLI"); auto_frente(c,930,1300,.7,pol=True,t=T+.1,placa="POLI")
    b=sin(T*6); mama(c,540,1620,1.32,mi=(-150,-250),md=(140,-330-40*max(0,b)),mnd="puno",bq="risa",cej=-.35,ab=.1 if int(T*2)%3==0 else 1,cr=.05*sin(T*4)); 
    with en(c,540+1.32*140,1620-1.32*(330+40*max(0,b)),1,.5): tr(c,[(0,20),(20,200)],26,INK); tr(c,[(0,20),(20,200)],12,h("e9e6f5"))
    for x,v,k in((170,1,1.1),(920,2,1.1)): m=abs(sin(T*11+v)); poli_c(c,x,1800,k,v,mi=(-40,-250),md=(60,-330-40*m),mnd="puno",bq="risa" if m>.5 else "sonrisa",mole=1,ab=.1,cej=-.4,cy=4*sin(T*11+v))
    rr(c,-40,1600,1160,110,20); ink(c,h("ffb36b"),13,(0,-14)); [rr(c,i*120-40,1700,120,90,0) or ink(c,h("ffffff") if i%2 else h("ff5d73"),9,None) for i in range(10)]; olla(c,540,1610,1.15,T); plato(c,200,1612,1.05); plato(c,890,1612,1.05); poli_c(c,330,2210,1.15,0,bq="risa",mole=1,ab=.1,cej=-.4,cy=5*sin(T*12),mi=(-60,-300),md=(120,-330)) if 0 else None
_m=t_mole
def t_mole(c,u,d,T): _m(c,u,d,T); u>.55 and globo(c,"¿HAY MÁS?",800,560,440,170,60,430,pop(u-.55,.16),92)
def t_yo5(c,u,d,T):
    q=pop(u,.2); cam(c,1.02+.08*ss(u,0,d),540,960); fondo(c,"plaza_t"); rojo_azul(c,T,.24)
    for s,v in((-1,1),(1,2)): poli_c(c,540+s*370,1640,1.12,v,mi=(140,-370) if s<0 else (-90,-200),md=(110,-200) if s<0 else (-140,-370),mni="dedo" if s<0 else "puno",mnd="dedo" if s>0 else "puno",mole=1,bq="habla",bo=.5+.5*sin(T*18+s),cej=.55,ira=.4,mira=(-s*.7,.2),giro=-s*.8)
    chavo(c,540,1880,1.5,"juego",mi=(-150,-470),md=(150,-470),mni="abre",mnd="abre",ai=-1.9,ad=-1.25,diad=False,bq="tiembla",cej=-.8,pup=.3,mira=(0,-.95),alto=(14,14),sudor=3,tizne=.7)
    for i in range(5): v=u-.05-i*.09; v>0 and estrella(c,540+(i-2)*190,420+36*abs(i-2)-240*(1-pop(v,.16)),94,h("ffd83d") if int(T*6+i)%2 else h("fff3b0"),0,13)
def t_jet1(c,u,d,T):
    fondo(c,"cielo"); tira(c,"lejos",T*900); tira(c,"cerca",T*1900); piso_lado(c,T*3000); q=ss(u,.05,d); auto_lado(c,-40-300*q,1760,.95,pol=True,t=T,giro=T*30)
    jet(c,330+420*q,1420-720*q*q,1.35,-.42*q,T,1.6,lambda c:chavo(c,86,150,.62,piernas=False,diad=False,bq="risa",viento=.8,cej=.3,giro=.6,brazos=False)); [humo(c,60-i*80+200*q,1540-i*10,60,((T*4+i/3)%1),h("ffe9d6"),5,i) for i in range(3)]; stars(c,5,9,250,1000,1)
def nubes(c,T,y,k,v,s=0,f=(1,1,1,1)):
    for i in range(5):
        x=(i*330+s*97-T*v)%1650-280; 
        for a,b,r in((0,0,90),(90,-46,110),(190,-8,92),(270,14,66),(-74,18,60)): ov(c,x+a*k,y+b*k,r*k); c.set_source_rgba(*f); c.fill()
        c.rectangle(x-130*k,y+14*k,460*k,64*k); c.set_source_rgba(*f); c.fill()
def t_nubes(c,u,d,T):
    fondo(c,"azul"); nubes(c,T,760,.55,240,1,h("ffffff",.7)); y=1010+22*sin(T*2.2); k=1.55
    jet(c,500,y,k,-.05+.03*sin(T*1.7),T,1,lambda c:chavo(c,86,150,.66,piernas=False,diad=False,lentes=True,bq="ancha",cej=.2,giro=.3,viento=.5,mi=(-150,-430),md=(120,-430),brazos=False)); nubes(c,T,1500,1.15,900,2); nubes(c,T,1760,1.7,1500,3,h("eaf7ff")); 
    ficha(c,f"ALTURA: {int(10000-1500*(1-ss(u,0,.7))):,} M",540,430,74,h("ffd83d"),pop(u,.2))
def t_cuenta(c,u,d,T):
    q=ss(u,.2,d); fondo(c,"azul"); nubes(c,T,700,.8,300*(1-q),1,h("ffffff",.8)); c.set_source_rgba(.16,0,.2,.72*ss(u,d*.35,d*.8)); c.paint(); cam(c,1+.34*q,540,900)
    s=ss(u,.55,.95); ov(c,540,1000,640,820); c.set_source_rgba(.65,.93,1,.25); c.fill()
    chavo(c,540,2170,2.3,"juego",mi=(-90,-250),md=(90,-250),diad=False,bq="sonrisa" if s<.4 else("recta" if u<d*.6 else "tiembla"),cej=-.75*s,mira=(0.0,.0),pup=.46-.24*q,alto=(18*s,18*s),sudor=int(4*ss(u,d*.45,d)),lentes=s<.05,cr=.02*sin(T*30)*(u>d*.6))
    if s>=.05: 
        with en(c,540,2170-540*2.3+0+230*s+700*max(0,u-1.0)**2,2.3,.12*s): 
            for g in(-1,1): curva(c,[(g*58-52,-22),(g*58,-30),(g*58+52,-22),(g*58+46,28),(g*58,44),(g*58-46,28)],True,.8); ink(c,lin(0,-30,0,44,(0,h("2b1b4d")),(1,h("ff5fa2"))),10,None)
            tr(c,[(-12,-10),(12,-10)],12,INK)
    ov(c,540,1000,690,900); c.set_line_width(90); c.set_source_rgba(*h("4a3f63")); c.stroke(); ov(c,540,1000,650,856); c.set_line_width(11); c.set_source_rgba(*INK); c.stroke()
def t_sombra(c,u,d,T):
    q=ss(u,0,d*.8); fondo(c,"cielo_n"); c.set_source(rad(540,900,1100,(0,h("ff3b5c",.55)),(1,h("3a0a4a",.35)))); c.paint(); temblor(c,T,5*q); cam(c,1+.06*q,540,960)
    with en(c,560,985+600*(1-q),2.9): cab_mama(c,0,0,1,.02*sin(T*3),bq="recta",ira=.8,cej=.8,lid=.24,somb=1,brillo=h("ff4a3b"),mira=(0,0)); 
    c.push_group()
    with en(c,560,985+600*(1-q),2.9): cab_mama(c,0,0,1,.02*sin(T*3),bq="recta",ira=.8,cej=.8,lid=.24,somb=1)
    c.pop_group(); nubes(c,T,1330,1.35,160,2,h("8a4a9a")); nubes(c,T,1560,1.7,300,1,h("b46ab0"))
    jet(c,430+20*sin(T*2),1500+14*sin(T*5),.62,.03*sin(T*20),T,1,lambda c:chavo(c,86,150,.66,piernas=False,diad=False,bq="grito",cej=-.8,pup=.28,mira=(0,-.9),giro=.1,brazos=False)); nubes(c,T,1800,2.0,700,3,h("d99ac8"))
def cuenta(n):
    def f(c,u,d,T):
        o=lab(T,"m"); c.set_source_rgba(*h(("5a1440","4a0f3c","2a0628")[n])); c.paint(); 
        for i in range(24): a=i*2*pi/24+T*.1; poli(c,[(540,900),(540+1700*cos(a),900+1700*sin(a)),(540+1700*cos(a+.12),900+1700*sin(a+.12))]); c.set_source_rgba(*h(("a01f55","8f1446","6a0b3a")[n],.75)); c.fill()
        temblor(c,T,(3,6,12)[n]*(o>.05)); cam(c,(1,1.12,1.0)[n]+.05*ss(u,0,d),540,960); b="habla" if o>.06 else "recta"
        if n<2: mama(c,470,2230-60*n,1.98,mi=(-125,-300),md=(190,-560),mnd=("dedo","dos")[n],ad=-1.45,bq=b,bo=o*.8,ira=.55+.2*n,cej=.55+.15*n,lid=.26,somb=.35+.25*n,vena=n,brillo=None)
        else: mama(c,540,3080,3.7,brazos=None or None,bq=b,bo=o*.8,ira=.9,cej=.95,lid=.26,somb=.9,vena=1.1+.2*sin(T*20),brillo=h("ff3b3b")) if 0 else cab_mama(c,540,1000,3.1+.05*sin(T*40)*(o>.05),0,bq=b,bo=o*.8,ira=.9,cej=.95,lid=.22,somb=.9,vena=1.1+.2*sin(T*20),brillo=h("ff4a3b"))
        k=pop(u,.13); texto(c,("1","2","2½")[n],(880,845,770)[n],(500,480,330)[n],(420,400,330)[n],h(("ffd83d","ff9a2e","ff3b3b")[n]),k,.1,.1,"Poppins")
    return f
def hielo(c,u):
    a=ss(u,.12,.3); c.set_source_rgba(*h("7fd0ff",.40*a)); c.paint()
    for i in range(16): x=i*76-20; l=(90+70*((i*37)%5)/4)*a; poli(c,[(x,-5),(x+82,-5),(x+41,l)]); c.set_source_rgba(*h("e6f8ff",.95)); c.fill()
def t_congela(c,u,d,T):
    q=min(u,.14); t=T-u+q; cam(c,1.02+.05*ss(u,0,d),540,980); fondo(c,"plaza_t"); f=u>.14; heli(c,700,520,1.0,t); auto_lado(c,820,1330,.8,h("4fb3ff"),giro=t*20)
    c.push_group(); poli_c(c,250,1800,1.32,2,mi=(-40,-250),md=(70,-380),mnd="puno",bq="ancha",mole=1,mira=(.7,-.6) if f else (0,.3),pup=.28 if f else .42,cej=-.6,alto=(12,12),frio=.5*f); 
    c.save(); c.translate(250+92,1800-500); ov(c,22,0,54,40,-.4); ink(c,h("ffd98a"),10,(0,-8)); ov(c,30,-14,40,16,-.4); c.set_source_rgba(*h("6b2c12")); c.fill(); c.restore()
    turista(c,800,1800-(40 if f else 20*abs(sin(T*14))),1.25,.1,mi=(-160,-330),md=(170,-500),bq="grito" if f else "sonrisa",mira=(-.6,-.5),hielo=.8*f); 
    for x,y in((300,760),(420,690)): tr(c,[(x-46,y-22),(x-12,y),(x,y-8),(x+12,y),(x+46,y-22)],12,INK)
    c.pop_group_to_source(); c.paint(); hielo(c,u); f and u<.3 and (c.set_source_rgba(1,1,1,.6*(1-(u-.14)/.16)),c.paint())
def t_coco(c,u,d,T):
    cam(c,1.02+.04*u,540,980); fondo(c,"plaza_t"); ov(c,540,1760,700,150); c.set_source_rgba(*h("3aa0d8")); c.fill(); ov(c,540,1740,560,90); c.set_source_rgba(*h("7fd6ff",.6)); c.fill(); s=ss(u,.62,.85)
    hielo(c,9) if 0 else None; a=.34+.75*s; 
    if s<.5:
        turista(c,700,1660,1.12,.10*sin(T*26),mi=(-150,-520+30*sin(T*30)),md=(150,-520+30*cos(T*30)),mira=(-.5,.6),bo=.9); coco(c,300,1640,1.12,.42,mira=(.5,-.7))
    else:
        v=u-.72; w=cl(v/.42); X=700+190*w; Y=1660+40*w-330*sin(w*pi); coco(c,300-50*ss(v,0,.4),1650,1.12,1.0-.45*ss(v,.3,.6),mira=(.1,-1),manos=ss(v,.15,.35)); turista(c,X,Y-(26*abs(sin(T*15)) if w>=1 else 0),1.12,(-.9*sin(w*pi) if w<1 else .07*sin(T*15)),mi=(-165,-470+(20*sin(T*30))),md=(165,-470),bq="grito",mira=(-.8,.2)); [gota(c,120+i*60,1330-60*((T*1.5+i/3)%1),1.2) for i in range(2)]
    c.set_source_rgba(*h("7fd0ff",.18)); c.paint()
def t_aterriza(c,u,d,T):
    cam(c,1.02+.03*u,540,980); fondo(c,"plaza_t"); q=ss(u,0,.35); jet(c,760,1210-260*(1-q),.92,.02,T,.2*(1-q),de=-1); [humo(c,560+i*170,1330,50,cl(u*1.4-.3),h("ffe9d6"),5,i) for i in range(3)] if .2<u<1 else 0
    w=ss(u,.15,d); ph=T*9; mama(c,250,1840,1.5,mi=(-125,-300),md=(125,-300),bq="recta",ira=.6,cej=.6,lid=.3,mira=(.8,.4),giro=.6,cr=.03)
    chavo(c,1010-230*w,1800,1.12,"juego",mi=(-60,-190),md=(60,-190),diad=False,bq="triste",cej=-.8,lid=.38,mira=(-.2,.95),giro=-.5,cy=24,cr=-.12,fase=ph,viento=-.6)
def t_peina(c,u,d,T):
    cam(c,1.02+.05*ss(u,0,d),540,960); fondo(c,"plaza_t"); a=ss(u,d*.40,d*.52); r=sin(T*11)
    for x,v in((130,1),(950,2),(560,0)): poli_c(c,x,1400,.86,v,mi=(-30,-330),md=(30,-330),bq="risa",ab=.1,cej=-.3,mole=v!=0,cy=8*abs(sin(T*13+v)))
    p=ss(u,d*.45,d*.8); chavo(c,735,2040,1.42,"juego",mi=(-60,-190),md=(60,-190),diad=False,bq="dientes" if a>.5 else "tiembla",ab=.1 if a>.5 else 1,cej=-.7,mira=(-.7,-.6),peinado=p>.35,cr=.07*r*a,sudor=1)
    if a<.5: mama(c,205,2130,1.7,mi=(-125,-300),md=(80,-500),mnd="abre",ad=-1.7,bq="grito",bo=.35,ab=.1,cej=.2,giro=.3); 
    else: mama(c,205,2130,1.7,mi=(-125,-300),md=(258+16*r,-606-10*r),mnd="abre",ad=-.35+.3*r,bq="sonrisa",cej=-.2,mira=(.9,-.1),giro=.7)
    if a<.5: [gota(c,420+i*30,1190+i*34,1.0) for i in range(3)]
    else: [tr(c,[(660+i*70,985-20*r),(680+i*70,945-20*r)],10,(1,1,1,.9),cur=False) for i in range(4)]
def t_apaga(c,u,d,T):
    g=.52; q=ss(u,.05,g); k=ss(u,g,g+.12); fondo(c,"cuarto")
    def esc(c):
        if u<g: 
            with en(c,0,-330): c.set_source_surface(bg("plaza_t"),0,0); c.paint(); chavo(c,540,1500,.9,"juego",diad=False,peinado=True,bq="triste",cej=-.8,mi=(-60,-190),md=(60,-190))
        else: c.set_source_rgba(.02,.01,.05,1); c.paint(); w=1-k; w>0 and (rr(c,540-430*w,700-6,860*w+4,12,6),c.set_source_rgba(1,1,1,1),c.fill()); k>=1 and (ov(c,540,700,14*max(0,1-(u-g-.12)/.35)+.1),c.set_source_rgba(1,1,1,1),c.fill())
    tele(c,110,420,860,560,esc)
    with en(c,540,1420,1): rr(c,-430,-120,860,240,34); ink(c,h("f4f4fb"),14,(-10,-16)); rr(c,-430,-16,860,24,0); c.set_source_rgba(*h("2e2550")); c.fill(); ov(c,250,60 if 0 else 62,44); ink(c,h("22d3c5") if u<g else h("5a5470"),11,None); tr(c,[(250,38),(250,60)],9,INK); [tr(c,[(-360,50+i*22),(-120,50+i*22)],9,h("bdb8cf")) for i in range(3)]
    x,y=790+300*(1-q),1482+260*(1-q); tubo(c,[([(1250,1950),(x+120,y+150)],150)],BATA,13); tubo(c,[([(x+130,y+160),(x+100,y+126)],170)],h("fff0f6"),13,False); mano(c,x+70,y+86,-2.25,"dedo",PIELM,1.75,-1)
    if u>g: c.set_source_rgba(.03,0,.12,.5*k); c.paint()
def icono(c,i,x,y,k):
    with en(c,x,y,k):
        if i==0: jet(c,0,10,.52,-.15,0,.6)
        if i==1:
            for s in(16,0): rr(c,-120,-62-s,240,124,14); ink(c,h("4ccf7b"),10,(-6,-8)); ov(c,0,-s,38); c.set_source_rgba(1,1,1,.85); c.fill()
            texto(c,"$",0,0,64,h("2a8f52"),lw=.02)
        if i==2: poli(c,[(-110,60),(-130,-60),(-56,-6),(0,-90),(56,-6),(130,-60),(110,60)]); ink(c,h("ffd83d"),11,(-8,-10)); [ (ov(c,a,b,15),ink(c,h("ff4f9a"),7,None)) for a,b in((-130,-64),(0,-96),(130,-64))]
def t_perdi(c,u,d,T):
    cam(c,1.02+.04*ss(u,0,d),540,1030); fondo(c,"cuarto_n"); rr(c,60,1090,960,330,60); ink(c,h("5b3a86"),14,None); rr(c,190,1180,700,260,90); ink(c,h("e6e0ff"),12,None); cab_chavo(c,540,1300,1.55,.04*sin(T*2),bq="triste",cej=-.6,lid=.30,mira=(0,-.5),diad=False,peinado=True,ojera=1)
    curva(c,[(-60,1560),(200,1470),(540,1500),(880,1470),(1140,1560),(1140,2000),(-60,2000)],True,.5); ink(c,h("22a7b8"),14,(0,-20)); [ (estrella(c,120+i*170,1650+70*(i%2),40,h("ffe98a"),.2,0)) for i in range(6)]; [mano(c,540+s*190,1500,pi/2,"puno",PIEL,1.6,s) for s in(-1,1)]
    for i,a in enumerate(TP):
        v=T-a
        if v>0: k=pop(v,.16); icono(c,i,222+i*318,620,k*.95); w=cl((v-.24)/.12); w>0 and [ (tr(c,[(222+i*318-110*g,510),(222+i*318-110*g+220*g*w,510+220*w)],l,f,cur=False)) for g in(1,-1) for l,f in((44,INK),(26,h("ff2b4e")))]
def t_pasillo(c,u,d,T):
    cam(c,1.0+.06*ss(u,0,d),600,1000); fondo(c,"pasillo"); w=ss(u,0,d); p=.5+.5*sin(T*13)*sin(T*5.3); poli(c,[(960,1506),(1016,1506),(700,H),(180,H)]); c.set_source_rgba(*h("7ff4ff",.10*p)); c.fill()
    chavo(c,260+250*w,1800,1.45,"pijama",fase=T*8,mi=(-70,-190),md=(95,-300),diad=False,ab=.6,lid=.42 if u<d*.75 else .05,bq="recta",ojera=1,giro=.7,mira=(.7,.1),cr=.05*sin(T*4),viento=-.3)
    x,y=260+250*w+1.45*112,1800-1.45*312; rr(c,x-34,y-74,68,110,10); c.set_source_rgba(*h("bfeeff",.75)); c.fill_preserve(); c.set_line_width(9); c.set_source_rgba(*INK); c.stroke(); ficha(c,"3:47 AM",540,300,84,h("8ffff4"),pop(u-.1,.2))
def juego_tv(c,T):
    with en(c,0,-250): c.set_source_surface(bg("calle_n"),0,0); c.paint(); calle_mov(c,T*3); palmas_mov(c,T*1.2,.4); [auto_frente(c,540+s*230,1180,.55,pol=True,t=T+s*.1,placa="POLI") for s in(-1,1)]; mama(c,540,1230,.72,corre=T*32,mi=(-150,-330+90*sin(T*32)),md=(150,-330-90*sin(T*32)),bq="risa",ira=.5,cej=.5,vuelo=.7)
    stars(c,5,9,430,980,1)
def sillon(c,x,y,k):
    with en(c,x,y,k): rr(c,-330,-330,660,760,120); ink(c,h("5a2f8f"),14,(-20,-20),.3); [ (rr(c,s*330-90,-60,180,520,80),ink(c,h("6d3aa8"),14,(-14,-14),.3)) for s in(-1,1)]; [ (ov(c,a,b,12),c.set_source_rgba(*h("3a1a66")),c.fill()) for a in(-150,0,150) for b in(-180,-40)]
def rulos_atras(c,x,y,k,T):
    with en(c,x,y,k,.05*sin(T*9)): ov(c,0,0,160,170); ink(c,PELO,10,(-12,-12),.2); [rulo(c,a,b,r,1.15) for a,b,r in((-100,-110,-.5),(0,-140,0),(100,-110,.5),(-110,-20,-.2),(0,-40,0),(110,-20,.2),(-80,66,.1),(60,72,-.1))]; tr(c,[(-168,30),(-160,-130),(0,-214),(160,-130),(168,30)],34,INK); tr(c,[(-168,30),(-160,-130),(0,-214),(160,-130),(168,30)],18,h("ff4f9a")); [ (rr(c,s*170-28,-20,56,96,24),ink(c,h("2e2550"),10)) for s in(-1,1)]
def t_sala(c,u,d,T):
    q=ss(u,0,d); cam(c,1.0+.10*q,540,980); fondo(c,"sala"); tele(c,140,440,800,560,lambda c:juego_tv(c,T)); c.set_source(rad(540,720,900,(0,h("8fd8ff",.18+.08*sin(T*17))),(1,h("8fd8ff",0)))); c.paint(); rulos_atras(c,540,1165,1.15,T); sillon(c,540,1620,1.15)
def t_mama(c,u,d,T):
    fondo(c,"pasillo"); c.set_source_rgba(.02,0,.1,.25); c.paint(); cam(c,1.05+.12*ss(u,0,d),540,960); p=.8+.2*sin(T*19)
    chavo(c,480,2230,2.3,"pijama",diad=False,bq="habla" if lab(T)>.08 else "o",bo=lab(T),cej=-.7,alto=(18,18),pup=.3,mira=(.5,0),giro=.35,brazos=False,viento=-.2); c.set_source(lin(1080,0,200,0,(0,h("7ff4ff",.42*p)),(1,h("7ff4ff",0)))); c.rectangle(-300,-300,1700,2600); c.fill()
def t_final(c,u,d,T):
    o=lab(T,"m"); g=cl(u/.16); temblor(c,T,5*(o>.1)); cam(c,1.0+.09*ss(u,0,d),540,960); fondo(c,"sala"); c.set_source(rad(540,700,1100,(0,h("8fd8ff",.45+.15*sin(T*21))),(1,h("5a4fd8",.0)))); c.paint(); sillon(c,540,1560,1.75)
    mama(c,540,2300,2.15,piernas=False,mi=(-58,-255+8*sin(T*31)),md=(58,-255+8*cos(T*29)),bq="habla" if o>.07 else "dientes",bo=o,ira=.1,cej=-.1+.5*abs(sin(T*7)),alto=(12,12),lid=0,pup=.27,mira=(.25*sin(T*15),-.05),diad=True,cr=.05*sin(T*8),giro=-1+g if g<1 else 0,vena=0); control(c,540,2300-2.15*262,1.9,.06*sin(T*25)); [ (tr(c,[(540+s*116-60,2300-592*2.15+a),(540+s*116-60+s*22,2300-592*2.15+a+b)],5,h("ff4a4a",.9),cur=False)) for s in(-1,1) for a,b in((-20,14),(20,-10))] if 0 else None
    stars(c,5,9,250,960,1); ficha(c,"3:48 AM",190,250,66,h("8ffff4"))
# ---------------- orden
TP=(tw("jet",1),tw("dinero"),tw("respeto"))
D=.05
YS={}
TOM=[(0,t_cuarto),(tw('cinco')-.12,t_ojo),(tw("y",0)-D,t_mete),(tw("iba")-.12,t_maneja),(tw("cuando")-D,t_retro),(tw("bata")-.32,t_bata),(tw("corriendo")-D,t_corre),(tw("180")-.25,t_180),(tw("pis")-.32,t_pisa),(tw("ella")-.1,t_quita),(tw("adi")-.12,t_adios),(tw("así")-D,t_callejon),(tw("eché")-.14,t_tel),(tw("cinco",1)-D,t_5est),(tw("veinte")-D,t_20pat),(tw("helic")-.18,t_heli),(tw("nomás")-.45,t_vio),(MA[0][0]-.06,t_comieron),(tw("nadie")+0,t_nadie),(tw("dos",0)-D,t_mole),(tw("cinco",2)-.25,t_yo5),(tw("robé")-.14,t_jet1),(tw("mil")-.34,t_nubes),(tw("entonces")-.1,t_cuenta),(tw("cuenta")-.1,t_sombra),(MA[1][0]-.05,cuenta(0)),(MA[1][1]+.12,t_congela),(MA[2][0]-.05,cuenta(1)),(MA[2][1]+.09,t_coco),(MA[3][0]-.05,cuenta(2)),(MA[3][1]+.2,t_aterriza),(tw("pein")-.16,t_peina),(tw("apag")-.2,t_apaga),(tw("perd")-D,t_perdi),(tw("madrug")-.45,t_pasillo),(tw("tele")-.25,t_sala),(tw("mamá",2)-.06,t_mama),(MA[4][0]-.08,t_final)]
TOM[18]=(MA[0][1]+.08,t_nadie)
YS={"t_retro":330,"t_cuarto":1580,"t_mete":300,"t_adios":340,"t_tel":430,"t_coco":420,"t_apaga":1185,"t_ojo":1640,"t_sombra":360,"t_perdi":1590,"t_nadie":1560,"t_cuenta":1600,"t_mama":1560,"t_comieron":1500,"t_final":1560,"t_quita":1500,"t_peina":1560,"t_mole":1800}
for k_ in range(len(P)): 
    if P[k_][1].lower().startswith("hasta"): P[k_][0]=max(P[k_][0],MA[2][1]+.1)
    if P[k_][1].lower().startswith("aterri"): P[k_][0]=max(P[k_][0],MA[3][1]+.2)
    if P[k_][1]=="Se" : P[k_][0]=max(P[k_][0],MA[1][1]+.12)
SUB="LE DIJE A MI MAMÁ:|5 MINUTOS MÁS|Y SE METIÓ|AL *GTA 6*|POR MÍ|YO IBA MANEJANDO|BIEN TRANQUILO|CUANDO LA VI|POR EL *RETROVISOR*|EN *BATA*|*CORRIENDO*|A *180*|LE PISÉ CON TODO|Y ELLA SE QUITÓ|LA *CHANCLA*|ADIÓS, *COCHE*|ASÍ QUE HICE ALGO|DE LO QUE NO ESTOY|*ORGULLOSO*|LE ECHÉ|A LA *POLICÍA*|*CINCO* ESTRELLAS|*VEINTE* PATRULLAS|UN *HELICÓPTERO*|Y MI MAMÁ|NOMÁS LOS VIO|Y LES DIJO:|NADIE HABÍA *COMIDO*|DOS MINUTOS DESPUÉS|LOS POLICÍAS|ESTABAN CON *ELLA*|Y LAS CINCO ESTRELLAS|LAS TENÍA *YO*|ME ROBÉ UN *JET*|A DIEZ MIL METROS|YA NADIE ME PODÍA|*ALCANZAR*|Y ENTONCES ESCUCHÉ|LA CUENTA|MÁS *PELIGROSA*|DEL MUNDO|SE *CONGELÓ*|LA CIUDAD ENTERA|HASTA EL *COCODRILO*|SOLTÓ AL TURISTA|ATERRICÉ *SOLITO*|"+open("sub_mid.txt").read().strip()+"|PERDÍ EL *JET*|EL *DINERO*|Y EL *RESPETO*|PERO EN LA MADRUGADA|ME LEVANTÉ POR AGUA|Y LA *TELE*|SEGUÍA *PRENDIDA*|¿*MAMÁ*?"
SUB=SUB.split("|"); n=sum(len(s.split()) for s in SUB); assert n==len(P),(n,len(P)," ".join(x for _,x in P))
CAP=[]; i=0
for s in SUB: CAP.append([P[i][0],s]); i+=len(s.split())
for k,L in {0:["¿Y USTEDES…","¿YA *COMIERON*?"],1:[],2:[],3:[],4:["¡*CINCO* MINUTOS","*MÁS*!"]}.items():
    a,b=MA[k]; [CAP.append([a+(b-a)*(j*(.52 if k==0 else .66)),s,"m"]) for j,s in enumerate(L)]
for k in(1,2,3): CAP.append([MA[k][0]-.05,"","m"])
CAP.sort(key=lambda x:x[0])
def subt(c,T,Y=1470):
    q=[x for x in CAP if x[0]-.04<=T]; 
    if not q or not q[-1][1] or (T<2.15 and "MINUTOS" in q[-1][1]): return
    s=q[-1][1]; u=T-q[-1][0]+.04; m=len(q[-1])>2; c.select_font_face("Anton"); tam=118; c.set_font_size(tam); w=lambda z:c.text_extents(z)[4]; L=s.split(); limp=[z.replace("*","") for z in L]
    ho=[]; on=False
    for z in L: a=on or z.lstrip("¿¡").startswith("*"); ho.append(a); on=(a and z.count("*")%2==1) if not on else z.count("*")%2==0
    sp=30; tot=sum(w(z) for z in limp)+sp*(len(L)-1); k=min(1,980/tot)*(.8+.2*pop(u,.12)); x=-tot/2
    with en(c,540,Y,k):
        X=x; pos=[]
        for z in limp: pos.append(X); X+=w(z)+sp
        for dy in(8,0):
            for z,a in zip(limp,pos): c.move_to(a,tam*.38+dy); c.text_path(z)
            c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(28); c.set_source_rgba(*INK); c.stroke()
        for z,a,g in zip(limp,pos,ho): c.move_to(a,tam*.38); c.text_path(z); c.set_source_rgba(*(h("ffd83d") if g else (h("ffc2dc") if m else (1,1,1,1)))); c.fill()
_v=None
def vin():
    global _v
    if _v is None: _v,c=lienzo(f=C.FORMAT_ARGB32); g=C.RadialGradient(540,900,700,540,900,1250); g.add_color_stop_rgba(0,.08,0,.2,0); g.add_color_stop_rgba(1,.08,0,.2,.42); c.set_source(g); c.paint()
    return _v
def cuadro(T,s,c,sub=True):
    c.identity_matrix(); c.reset_clip(); c.set_source_rgba(.1,.03,.2,1); c.paint(); i=max(k for k,(a,_) in enumerate(TOM) if a<=T+1e-6 or k==0); a,f=TOM[i]; b=TOM[i+1][0] if i+1<len(TOM) else FIN
    c.save(); f(c,T-a,b-a,T); c.restore(); c.new_path(); c.set_source_surface(vin(),0,0); c.paint(); sub and subt(c,T,YS.get(f.__name__,1470)); s.flush()
    return np.ndarray((H,W,4),np.uint8,s.get_data())
if __name__=="__main__":
    s,c=lienzo(); m=sys.argv[1]
    if m=="hoja":       # 2 cuadros por toma
        fr=[]; A=int(sys.argv[2]); B=int(sys.argv[3]); q=[float(x) for x in sys.argv[4].split(",")]
        for i in range(A,min(B,len(TOM))):
            a=TOM[i][0]; b=TOM[i+1][0] if i+1<len(TOM) else FIN
            for z in q: fr.append(cv2.resize(cuadro(a+(b-a)*z,s,c)[...,:3],(360,640),interpolation=cv2.INTER_AREA).copy()); cv2.putText(fr[-1],f"{i} {a+(b-a)*z:.1f}",(6,20),0,.6,(255,255,255),2)
        n=6; fr+=[np.zeros_like(fr[0])]*((-len(fr))%n); cv2.imwrite(sys.argv[5],np.vstack([np.hstack(fr[i:i+n]) for i in range(0,len(fr),n)]))
    if m=="lista": print([(i,round(a,2),f.__name__) for i,(a,f) in enumerate(TOM)],FIN)
    if m=="rend":
        f0,f1,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; f1=min(f1,int(FIN*30)); p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr0","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","17","-preset","veryfast","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",o],stdin=subprocess.PIPE)
        for k in range(f0,f1): p.stdin.write(cuadro(k/30,s,c).tobytes())
        p.stdin.close(); p.wait()
