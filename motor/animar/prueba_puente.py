# Escena de prueba: oficial + telégrafo de 3D Builds. python prueba_puente.py parte partes  -> clip/f_###.jpg
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('OUT','pr')
import escena_zh as E
from escena_zh import *
from objetos3d import *
S=float(os.environ.get('ESC','1'))
def puente():
    n=nodo(); g=nodo(); T=Telegrafo(g,True)
    p=Persona(estilo="traje",bigote=True,gorro="gorra",saco=("323c5c","222a45","121728"),pan=("323c5c","222a45","121728"),rasgos=RAS[1],edad=.35,pelo=("6a4a30","4a3222","2a1c16"),corbata=("1c1a22","141218","0a090c"))
    tablas(n,-2.2,2.2,-1.4,1.3)
    from barco_real import caja
    B=tono("f4efe2","c8cbd8","7f86a4"); Md=tono(*MAD)
    caja((0,1.25,.52),(2.4,.04,.52),B,n,.006)
    for i in range(-3,4): caja((i*.62,1.20,.52),(.24,.012,.36),tono("e6e0d4","b9bccc","767d9c"),n,.004)
    caja((0,1.22,1.08),(2.4,.09,.035),Md,n,.006)
    for i in range(-3,4): caja((i*.93+.31,1.25,1.7),(.045,.045,.62),Md,n,.005)
    caja((0,1.25,2.36),(2.4,.06,.06),Md,n,.005)
    limpia(); return n,g,T,p
LE=8; POS,YAW=(-.40,-.36,0),62
def pon(T,p,a,t=0.):
    T.mueve(a,respuesta=-120+120*ss((t*24-60)/9)); C=T.puno(a); w,d=agarre("d",C,(1,.05,-.25),(0,-1,0),.017); L=lambda q:lo(POS,YAW,q)
    p.pose(pos=POS,yaw=YAW,md=L(w),dd=(ld(YAW,d[0]),ld(YAW,d[1])),cd=(.8,.2,-.6),puno=(.3,.80),cab=(2,0,8),ojos=(.1,-.1),cejas=.6,boca=.25+.1*math.sin(t*9),cad=(0,0,-.07*max(0,-a)/120),tr=(5+LE*max(0,-a)/120,0,0),mi=(-.27,-.02,.93))
TOM=[(26,(.75,-2.5,1.50),(-.17,-.1,1.12),46),(56,(.42,-1.30,1.36),(-.05,-.1,.97),46)]
def ang(k):   # cuadro -> grados de la manija
    return -120+14*ss(k/26,.7,1) if k<26 else -106+106*ss((k-26)/24)
if __name__=='__main__':
    m=int(sys.argv[1]); N=int(sys.argv[2]); os.makedirs('clip',exist_ok=True); k0=0
    E.W,E.H=1080,1920
    for nt,cam,mira,le in TOM:
        ks=[k for k in range(k0,k0+nt) if k%N==m]
        if not ks: k0+=nt; continue
        escena(1080,1920,8); n,g,T,p=puente(); cel((50,0,-30)); camara(bpy.context.scene,cam,mira,le); T.mueve(-120)
        fo=pegar(noche(870,5),ren(n),0); vigila(dict(oficial=p),dict(tele=g))
        for k in ks:
            a=ang(k); t=k/24; pon(T,p,a,t)
            if k>=48: T._gira("martillo",-16.6*math.exp(-(k-49)**2/3.)+ (2*math.sin((k-49)*2)*math.exp(-(k-49)/5.) if k>50 else 0))
            c=choques(); f=fo.copy(); f=pegar(f,ren(g,p.n),5); u=(k-k0)/nt; f=cam2d(f,1.0+.07*u); vineta(f,.4)
            if k>=49: f=letra(f,"¡ALTO!",150,170,BL,(k-49)/5)
            cv2.imwrite(f'clip/f_{k:03d}.jpg',np.clip(f,0,255).astype(np.uint8),[1,94]); print("ok",k,round(a),c[:3],flush=True)
        k0+=nt
