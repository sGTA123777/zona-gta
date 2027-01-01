import subprocess,sys,json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
F=60;R="src/RhfZ_JUAH68.mp4";M="src/MYJrhKo2qQc.mp4";Y0=330
# (video, entrada, salida, [(t, centro x 0-1)], gamma, [(t, zoom)])
HH=1590;A=HH/1080
# (video, entrada, salida, centro x, gamma, zoom, ancla vertical 0=arriba 1=abajo)
S=[(R,1648.30,1651.35,[(1647,.53),(1649,.50),(1649.3,.56),(1649.5,.64),(1649.72,.50),(1652,.50)],.92,[(1649.72,1),(1651.4,1.25)],.42),
(M,183.26,184.36,[(182,.49),(184.4,.49)],.74,None,.5),
(M,185.16,187.10,[(185,.55),(185.6,.51),(186,.455),(186.4,.51),(188,.53)],.80,None,.5),
(M,817.05,819.31,[(816,.47),(817.5,.47),(818.1,.47),(818.75,.58),(819,.53),(819.3,.50)],.66,[(0,1.1)],.0),
(M,819.50,819.95,[(819,.50),(820.3,.50)],.66,[(0,1.1)],.3),
(M,1293.00,1294.33,[(1292,.50),(1297,.50)],.84,[(0,1.14)],1),
(M,1295.15,1296.35,[(1292,.50),(1297,.50)],.84,[(1295.1,1.2),(1296.5,1.6)],.5),
(M,1298.50,1299.62,[(1298,.53),(1299.3,.53),(1299.6,.60)],.84,[(0,1.17)],1),
(R,543.95,545.53,[(543,.50),(544.25,.47),(545,.50),(545.3,.55),(546,.55)],.78,[(0,1.12)],0),
(R,545.90,546.62,[(545.8,.47),(546.1,.47),(546.35,.52),(547,.50)],.80,[(0,1.15)],0),
("HOLD",0,0.86,None,None,None,0)]
T=[0]
for s in S:T.append(round(T[-1]+round((s[2]-s[1])*F)/F,4))
TOT=T[-1]
# tarjeta: (inicio, icono, texto, llegada)
CARD=[(0,"recto","Continúe recto","Llegada: 18:05"),(T[1]-1.3,"recal","Recalculando…","Llegada: 18:40"),(T[1],"derecha","Gire a la derecha","En 100 metros"),
(T[2]+.95,"recal","Recalculando…","Llegada: 21:15"),(T[3],"paso","Ceda el paso","Llegada: 21:15"),(T[4]-.32,"paso","Ceda el paso","Llegada: mañana"),(T[5],"atajo","Tome el atajo","Llegada: mañana"),(T[6]+.1,"atajo","Tome el atajo","Llegada: el lunes"),
(T[8],"recto","Siga las señales","En 50 metros"),(T[9]+.08,"fin","Ha llegado a su destino","")]
VO=[("recto",.02),("recal",T[1]-1.25),("derecha",T[1]+.0),("recal2",T[2]+.98),("paso",T[3]+.1),("atajo",T[5]+.08),("senales",T[8]+.0),("fin",T[9]+.10)]
G="/usr/share/fonts/truetype/google-fonts/Poppins-"
def icon(d,k,cx,cy,c):
    w=15
    if k=="recto":d.line([(cx,cy+48),(cx,cy-28)],fill=c,width=w);d.polygon([(cx-34,cy-16),(cx+34,cy-16),(cx,cy-58)],fill=c)
    elif k=="derecha":d.line([(cx-28,cy+48),(cx-28,cy-14),(cx+16,cy-14)],fill=c,width=w,joint="curve");d.polygon([(cx+10,cy-48),(cx+10,cy+20),(cx+54,cy-14)],fill=c)
    elif k=="atajo":d.line([(cx-30,cy+48),(cx-30,cy+18),(cx+14,cy-26)],fill=c,width=w,joint="curve");d.polygon([(cx-4,cy-50),(cx+42,cy-50),(cx+42,cy-4)],fill=c)
    elif k=="paso":d.polygon([(cx-54,cy-42),(cx+54,cy-42),(cx,cy+50)],outline=c,width=14)
    elif k=="recal":d.arc([cx-42,cy-42,cx+42,cy+42],30,320,fill=c,width=w);d.polygon([(cx+10,cy-26),(cx+56,cy-26),(cx+38,cy+14)],fill=c)
    elif k=="fin":
        d.ellipse([cx-36,cy-56,cx+36,cy+16],fill=c);d.polygon([(cx-31,cy-4),(cx+31,cy-4),(cx,cy+54)],fill=c);d.ellipse([cx-14,cy-34,cx+14,cy-6],fill=(15,110,80))
def card(k,t,s):
    col=(62,68,76) if k=="recal" else (13,104,76);im=Image.new("RGB",(1080,Y0),col);d=ImageDraw.Draw(im)
    big=Image.new("RGB",(150*3,170*3),col)
    small=Image.new("RGB",(150,170),col);icon(ImageDraw.Draw(small),k,75,88,(255,255,255));im.paste(small,(50,128))
    f=ImageFont.truetype(G+"Bold.ttf",76 if len(t)<20 else 62);g=ImageFont.truetype(G+"Medium.ttf",52)
    assert 215+d.textlength(t,font=f)<1045,t
    if s:d.text((215,118),t,font=f,fill=(255,255,255));d.text((217,222),s,font=g,fill=(190,232,214))
    else:d.text((215,166),t,font=f,fill=(255,255,255))
    return np.asarray(im)[...,::-1]
def main(out):
    pw=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r {F} -i - -c:v libx264 -crf 15 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}".split(),stdin=subprocess.PIPE)
    K=[(a,card(k,t,s)) for a,k,t,s in CARD];last=None;n=0
    for (v,a,b,xs,g,zs,anc) in S:
        N=round((b-a)*F)
        if v!="HOLD":
            p=subprocess.Popen(f"ffmpeg -nostdin -v error -ss {a:.4f} -i {v} -vf fps={F} -frames:v {N} -f rawvideo -pix_fmt bgr24 -".split(),stdout=subprocess.PIPE)
            lut=np.clip(255*(np.arange(256)/255.)**g,0,255).astype(np.uint8);tt,xx=zip(*xs)
        for j in range(N):
            if v=="HOLD":
                k=1+.05*j/N;h=cv2.warpAffine(last,np.float32([[k,0,540*(1-k)],[0,k,760*(1-k)]]),(1080,HH),flags=cv2.INTER_LINEAR)
            else:
                raw=p.stdout.read(1920*1080*3)
                if len(raw)==1920*1080*3:fr=np.frombuffer(raw,np.uint8).reshape(1080,1920,3)
                t=a+j/F;cx=1920*np.mean([np.interp(t+q,tt,xx) for q in np.linspace(-.1,.1,7)]);z=np.interp(t,*zip(*zs)) if zs else 1
                hh=1080/z;q=HH/hh;w=1080/q;cx=np.clip(cx,w/2,1920-w/2);top=(1080-hh)*anc
                h=cv2.warpAffine(fr,np.float32([[q,0,-(cx-w/2)*q],[0,q,-top*q]]),(1080,HH),flags=cv2.INTER_LANCZOS4)
                h=cv2.LUT(h,lut)
                if v==M and 1298<t<1300:
                    yc=cv2.cvtColor(h,cv2.COLOR_BGR2YCrCb).astype(np.float32)
                    if t<1299.16:ref=cv2.GaussianBlur(yc[...,1:],(0,0),45)
                    else:
                        m=np.clip((np.abs(yc[...,1]-128)-14)/14,0,1)[...,None];yc[...,1:]=yc[...,1:]*m+ref*(1-m);h=cv2.cvtColor(np.clip(yc,0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR)
                gr=cv2.cvtColor(h,cv2.COLOR_BGR2GRAY)[...,None].astype(np.float32);h=np.clip(gr+(h-gr)*1.16,0,255).astype(np.uint8);bl=cv2.GaussianBlur(h,(0,0),1.6);h=cv2.addWeighted(h,1.45,bl,-.45,0);last=h
            o=np.zeros((1920,1080,3),np.uint8);o[Y0:Y0+HH]=h;tv=n/F
            o[:Y0]=[c for a0,c in K if a0<=tv+1e-6][-1];pw.stdin.write(o.tobytes());n+=1
        if v!="HOLD":p.stdout.close();p.wait()
    pw.stdin.close();pw.wait()
if __name__=="__main__":print([round(x,2) for x in T]);main(sys.argv[1])
