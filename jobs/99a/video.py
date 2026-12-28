# 99a "Si Jason intenta enganar a Lucia": juego real en vertical, globos de mensaje y corazon roto propios
import sys, json, subprocess, functools, numpy as np, cv2
from dib import *
J=json.load(open("t.json")); P=J["w"]; EV=J["ev"]; FIN=round(J["fin"]+.10,3); w=lambda i:P[i][0]
S={"L":("src/rqiSTnp9r-0.mp4",2560,1440),"G":("src/LRWWFsGFVCI.mp4",2560,1440),"M":("src/gyGEkYIcpYY.mp4",2560,1440),"C":("src/rqiSTnp9r-0.mp4",2560,1440),"B":("src2/cp24LsISZWc.mp4",2560,1440)}
# inicio, fuente, seg, (cx, arriba, alto) inicio -> fin en fraccion del cuadro, gamma, contraste
T=[(0,"C",201.6,(.50,.05,.70),(.50,.05,.67),.60),(w(3)-.06,"L",267.72,(.655,.05,.56),(.655,.06,.53),.50),(w(6)-.05,"G",105.2,(.525,.09,.58),(.525,.09,.56),.88),(w(9)-.04,"G",183.4,(.43,.12,.68),(.43,.13,.65),.95),
(w(13)-.05,"G",56.6,(.50,.02,.83),(.52,.02,.83),.85),(w(19)-.05,"G",69.3,(.47,.03,.80),(.47,.03,.78),.85),(w(23)-.05,"G",76.4,(.505,.10,.66),(.505,.10,.64),.85),(w(28)-.05,"G",86.2,(.53,.28,.56),(.53,.28,.55),.85),(w(30)-.05,"G",107.0,(.505,.10,.70),(.505,.10,.67),.85),(w(35)-.02,"G",113.2,(.52,.09,.66),(.52,.09,.63),.85),
(w(47)-.05,"G",130.9,(.735,.05,.79),(.735,.05,.77),1.0),(w(50)-.02,"G",134.0,(.425,.04,.80),(.425,.05,.77),.95),(EV["llamada"]+.04,"G",140.35,(.425,.13,.62),(.425,.13,.60),.95),(w(54)-.05,"G",103.2,(.53,.10,.52),(.53,.10,.50),.88),(w(60)-.05,"G",156.2,(.425,.14,.58),(.425,.14,.56),.95),(w(64)-.04,"G",97.2,(.545,.24,.52),(.545,.24,.50),.88),(w(67)-.04,"G",174.6,(.425,.05,.79),(.425,.06,.76),.95),(w(71)-.02,"G",118.7,(.50,.05,.72),(.50,.05,.72),.85),
(w(78)-.05,"M",109.0,(.445,.10,.74),(.445,.10,.71),.95),(w(83)-.05,"M",151.8,(.47,.12,.62),(.47,.13,.58),.62),(w(88)-.04,"M",213.2,(.42,.05,.79),(.44,.05,.78),.88),(w(91)+.05,"M",218.0,(.42,.05,.79),(.44,.05,.79),.85),(w(95)-.04,"M",257.08,(.40,.03,.80),(.40,.03,.78),.62),(w(99)-.04,"M",273.6,(.50,.02,.82),(.50,.02,.80),.60),(w(102)-.16,"M",276.12,(.475,.12,.66),(.475,.12,.64),.66),(w(106)-.03,"M",280.25,(.74,.17,.66),(.74,.17,.63),.62),(w(107)-.05,"M",306.4,(.535,.17,.50),(.535,.17,.48),.72),(EV["ups"]+.02,"M",315.4,(.475,.18,.52),(.475,.18,.49),.72),
(w(112)-.05,"C",123.6,(.47,.05,.79),(.47,.05,.77),.62),(w(118)-.05,"C",179.0,(.53,.04,.70),(.53,.04,.68),.62),(w(121)-.05,"C",200.0,(.50,.04,.72),(.50,.04,.70),.60),(w(128)-.05,"C",225.4,(.50,.03,.66),(.50,.03,.63),.58),(w(135)+.1,"C",234.2,(.505,.09,.58),(.505,.09,.55),.56),(w(141)-.05,"C",246.0,(.50,.04,.68),(.50,.04,.66),.58),(w(145)+.1,"C",257.2,(.505,.09,.58),(.505,.09,.55),.56),(w(149)-.05,"C",264.4,(.49,.04,.72),(.49,.04,.72),.60),(w(151)-.10,"L",266.75,(.655,.0,.72),(.655,.03,.55),.50),
(w(159)-.10,"B",511.65,(.42,.04,.80),(.42,.05,.78),.90),(w(167)-.04,"L",268.9,(.655,.05,.54),(.655,.06,.50),.50)]
NC=int(FIN*30)
def lut(g,f="G"):
    x=np.arange(256)/255; q=.16
    if f=="C": x=np.clip((x-.028)/.972,0,1); q=.62
    if f=="L": x=np.clip((x-.035)/.80,0,1); g=.56; q=.95
    y=x**g; y=(1-q)*y+q*(y*y*(3-2*y)); return (np.clip(y,0,1)*255).astype(np.uint8)
def toma(i):
    a,f,t,A,B,g=T[i]; b=T[i+1][0] if i+1<len(T) else FIN+.1; k0,k1=round(a*30),min(round(b*30),NC); n=k1-k0; p,W_,H_=S[f]
    c=subprocess.Popen(["ffmpeg","-v","error","-ss",str(t),"-i",p,"-vf","fps=30","-frames:v",str(n),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE,bufsize=W_*H_*3); L=lut(g,f); u=None
    for k in range(n):
        d=c.stdout.read(W_*H_*3); 
        if len(d)==W_*H_*3: u=np.frombuffer(d,np.uint8).reshape(H_,W_,3)
        q=k/max(1,n-1); q=q*q*(3-2*q); cx,y0,h_=[p_+(r_-p_)*q for p_,r_ in zip(A,B)]; h_=min(h_,.835); y0=min(y0,.842-h_); h2=h_*H_; w2=h2*9/16; s=1080/w2; M=np.float32([[s,0,-(cx*W_-w2/2)*s],[0,s,-y0*H_*s]])
        v=cv2.warpAffine(u,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); v=cv2.LUT(v,L); bl=cv2.GaussianBlur(v,(0,0),2.0); v=cv2.addWeighted(v,1.38,bl,-.38,0)
        yield k0+k,v
    c.stdout.close(); c.wait()
AV=None
def avatar():
    global AV
    if AV is None:
        d=subprocess.run(["ffmpeg","-v","error","-ss","236","-i",S["C"][0],"-frames:v","1","-f","rawvideo","-pix_fmt","bgra","-"],capture_output=True).stdout; u=np.frombuffer(d,np.uint8).reshape(1440,2560,4)[1203:1259,2195:2251].copy(); u=cv2.resize(u,(116,116),interpolation=cv2.INTER_CUBIC); u[...,3]=255
        AV=(u,C.ImageSurface.create_for_data(bytearray(u.tobytes()),C.FORMAT_ARGB32,116,116))
    return AV[1]
def fuente(c,n,t,b=False): c.select_font_face(n,C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if b else C.FONT_WEIGHT_NORMAL); c.set_font_size(t)
def globo(c,s,u,y=520):
    k=pop(u,.20); sh=6*sin(u*70)*max(0,1-u/.35)
    with en(c,540+sh,y,k):
        c.save(); c.translate(0,14); rr(c,-430,-125,860,250,44); c.set_source_rgba(0,0,0,.45); c.fill(); c.restore(); rr(c,-430,-125,860,250,44); c.set_source_rgba(.93,.92,.94,.97); c.fill(); poli(c,[(-430,60),(-430,125),(-468,150),(-380,124)]); c.fill()
        c.save(); ov(c,-335,-45,50); c.clip(); c.translate(-393,-103); c.set_source_surface(avatar(),0,0); c.paint(); c.restore()
        fuente(c,"Poppins",56,True); c.move_to(-262,-25); c.set_source_rgba(.12,.11,.15,1); c.show_text("Lucía"); fuente(c,"Poppins",66); c.move_to(-385,80); c.show_text(s); c.new_path()
def corazon(c,u,d):
    k=pop(u,.18); r=ss(u,.30,.42); a=1-ss(u,d-.15,d)
    with en(c,540,560-20*u,.86*k):
        c.push_group(); tr(c,[(-300,10),(-190,10)],46,(1,1,1,1),cur=False); tr(c,[(-300,10),(-190,10)],26,h("4b3fd0"),cur=False)
        for s in(-1,1):
            with en(c,70+s*20*r,10,1,s*.13*r):
                c.save(); z=[(0,-170),(26,-70),(-22,-10),(24,60),(0,240)]; q=[(s*400,-300)]+[(s*400,300)]; poli(c,z+[(s*400,300),(s*400,-300)]) if r>0 else c.rectangle(0 if s>0 else -400,-300,400,600); c.clip()
                c.new_path(); c.move_to(0,170); c.curve_to(-210,30,-190,-150,-90,-150); c.curve_to(-40,-150,-8,-120,0,-80); c.curve_to(8,-120,40,-150,90,-150); c.curve_to(190,-150,210,30,0,170); c.close_path()
                c.set_source_rgba(1,1,1,1); c.set_line_width(52); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgba(*h("9d93ff")); c.fill_preserve(); c.set_source_rgba(*h("4b3fd0")); c.set_line_width(26); c.stroke(); c.restore()
        c.pop_group_to_source(); c.paint_with_alpha(a)
def chip(c,n,u):
    k=min(1,u/.15); s=f"INTENTO {n}/3"; fuente(c,"Anton",50); e=c.text_extents(s); W_=e[2]+60
    c.push_group(); rr(c,540-W_/2,236,W_,82,20); c.set_source_rgba(.05,.04,.08,.78); c.fill(); c.move_to(540-e[2]/2-e[0],296); c.set_source_rgba(1,1,1,1); c.show_text(s); c.new_path(); c.pop_group_to_source(); c.paint_with_alpha(k)
SUB="Si Jason intenta|engañar a Lucía|en GTA 6,|el juego lo humilla.|Intento uno:|la chica del gym.|Se le acerca solita,|le pide que la vea|hacer sentadillas|y le da su número.|En ese segundo|sale un corazón roto.|Ya perdiste puntos|con Lucía.|Y cuando Jason|por fin le marca,|ella no se acuerda|de él.|¿El dominicano guapo?|No.|¿El señor canoso?|Tampoco.|Y le cuelga,|porque su cita|ya salió del baño.|Intento dos:|Mandy, la vecina.|Descompone cosas|de su casa|nomás para que Jason|vaya a arreglarlas.|Pero de la tubería,|él saca algo|que parece un dedo.|Humano.|¿Y ella qué le dice?|Pero el tercero|es el peor.|En un club,|una cantante famosa|lo saca a bailar|y a media canción|le llega un mensaje.|Es Lucía.|~ ~ ~|Jason sigue bailando.|Otro mensaje.|~ ~ ~|Y sí,|ahí estaba ella.|En el balcón.|Viéndolo todo.|En GTA 6|te perdonan|robar un banco…|pero esto,|jamás.".split("|")
i=0; CAP=[]
for s in SUB: CAP.append((w(i)-.05,s)); i+=len(s.split())
assert i==len(P),(i,len(P))
JU=[(EV["llamada"]+.42,EV["llamada"]+1.88,"—¿Bueno? ¿Quién habla?"),(EV["ups"]+.05,EV["ups"]+.62,"—Ups…"),(EV["ups"]+.62,w(112)-.06,"—Se me había olvidado eso.")]
def sub(c,t):
    for a,b,s in JU:
        if a<=t<b: return txt(c,s,t-a,True,1560 if a>=EV['ups'] else 1400)
    if any(a-.45<=t<b for a,b,_ in JU[:1]) : return
    q=[x for x in CAP if x[0]<=t]
    if q and not q[-1][1].startswith("~") and not(EV["ups"]<t<EV["ups"]+2.0): txt(c,q[-1][1],t-q[-1][0],False,1560 if w(99)-.06<=t<w(107)-.06 else 1400)
def txt(c,s,u,dial=False,Y=1400):
    c.select_font_face("Poppins",C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD); tam=84; c.set_font_size(tam); e=c.text_extents(s); k=min(1,960/e[2])*(.90+.10*pop(u,.10))
    with en(c,540,Y,k):
        if dial: rr(c,-e[2]/2-34,-74,e[2]+68,136,30); c.set_source_rgba(.05,.04,.08,.80); c.fill()
        c.move_to(-e[2]/2-e[0],28); c.text_path(s); c.set_line_join(C.LINE_JOIN_ROUND)
        if not dial: c.set_source_rgba(0,0,0,1); c.set_line_width(20); c.stroke_preserve()
        c.set_source_rgba(1,1,1,1); c.fill()
def capa(v,t,limpio=False):
    b=np.dstack([v,np.full((1920,1080),255,np.uint8)]).copy(); s=C.ImageSurface.create_for_data(b,C.FORMAT_RGB24,1080,1920); c=C.Context(s)
    if not limpio:
        for n,a,z in((1,w(13),w(78)-.05),(2,w(78),w(112)-.05),(3,w(112),w(149)-.05)):
            if a<=t<z: chip(c,n,t-a)
        a,z=w(38)-.05,w(47)-.10
        if a<=t<z: corazon(c,t-a,z-a)
        for a,z,m in((w(136)-.05,w(144)-.45,"¿Qué estás haciendo?"),(w(146)-.30,w(149)-.05,"Te estoy viendo… 👀")):
            if a<=t<z: globo(c,m.replace(" 👀",""),t-a)
        sub(c,t)
    s.flush(); return b[...,:3]
if __name__=="__main__":
    m=sys.argv[1]
    if m=="hoja":
        O=[]
        for i in range(len(T)):
            L=list(toma(i)); 
            for k in(1,len(L)//2,len(L)-1) if len(L)>40 else (len(L)//2,): n,v=L[k]; f=cv2.resize(capa(v,n/30),(270,480),interpolation=cv2.INTER_AREA); cv2.putText(f,f"{i} {n/30:.1f}",(5,18),0,.55,(0,255,255),2); O.append(f)
        n=12; O+=[np.zeros_like(O[0])]*((-len(O))%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(O[i:i+n]) for i in range(0,len(O),n)]))
    else:
        i0,i1,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","16","-preset","fast","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",o],stdin=subprocess.PIPE)
        for i in range(i0,min(i1,len(T))):
            for n,v in toma(i): p.stdin.write(capa(v,n/30).tobytes())
        p.stdin.close(); p.wait()
