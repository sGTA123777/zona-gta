import sys; sys.path.insert(0,'/home/claude/zb/motor/animar')
from estilo_zh import *
W,H=1080,1920
# --- escena 1: cubierta de noche
f=degradado(W,H,[(0,(10,12,38)),(.45,(38,44,104)),(.62,(74,84,150)),(1,(74,84,150))]); estrellas(f,170,.5)
f=ola(f,1130,10,60,(26,38,92)); f=ola(f,1165,10,80,(20,30,76),1)
halo(f,(960,300),120,(255,190,110),.55)
def poli(p,c): cv2.fillPoly(f,[np.int32(p)],tuple(float(x) for x in c[::-1]),cv2.LINE_AA)
for k in range(262,1090,136):
    y=1236+(k-262)*-.03; cv2.line(f,(k,int(y)),(k,int(y+250)),(228,232,240),13,cv2.LINE_AA)
for d,g in ((0,20),(88,9),(170,9)): cv2.line(f,(262,1236+d),(1080,1212+d),(236,240,246),g,cv2.LINE_AA)
poli([(0,1640),(262,1484),(1080,1450),(1080,1920),(0,1920)],(150,98,70))
for i in range(-9,16): cv2.line(f,(420+i*62,1470),(420+i*175,1920),(48,66,104),4,cv2.LINE_AA)
poli([(0,0),(230,0),(230,1502),(0,1640)],(206,200,214)); poli([(230,0),(262,0),(262,1482),(230,1500)],(120,122,160))
for y in (250,640,1030):
    cv2.circle(f,(112,y),66,(70,48,40),-1,cv2.LINE_AA); cv2.circle(f,(112,y),52,(120,205,255),-1,cv2.LINE_AA); poli([(75,y-28),(105,y-46),(150,y+20),(128,y+44)],(255,236,176)); halo(f,(112,y),60,(255,190,90),.35)
s=np.zeros_like(f); cv2.ellipse(s,(545,1800),(330,60),0,0,360,(1,1,1),-1); f*=1-.5*cv2.GaussianBlur(s,(0,0),12)
vineta(f); pegar(f,'p1.png',6,30,45); f=texto(f,"EL PANADERO",120,86); f=texto(f,"DEL TITANIC",218,86,(255,205,70)); cv2.imwrite('e1.jpg',np.clip(f,0,255),[1,93])
# --- escena 2: en el agua con el barco hundiéndose
f=degradado(W,H,[(0,(6,9,30)),(.3,(24,34,88)),(.5,(58,82,146)),(1,(30,50,110))]); estrellas(f,190,.42,3); halo(f,(480,760),260,(255,190,100),.28)
b=cv2.imread('b.png',-1); pegar(f,b,4,0,int(sys.argv[1])); wl=960
f=ola(f,wl,16,46,(30,56,122),.4,(150,190,235)); 
for i,(y,c) in enumerate(((1040,(26,49,110)),(1120,(23,43,99)),(1210,(20,38,90)))): f=ola(f,y,20,70+i*16,c,i*1.7,(66,104,176))
for (x,y,l) in ((160,1010,60),(430,1075,90),(840,1030,70),(900,1160,80),(90,1180,90)): cv2.line(f,(x,y),(x+l,y),(150,205,250),6,cv2.LINE_AA)
pegar(f,'p2.png',6,0,int(sys.argv[2]),(.80,.80,.84)) if 0 else pegar(f,'p2.png',6,0,int(sys.argv[2]),(1.0,.93,.86))
f=ola(f,1560,26,62,(24,52,120),.9,(205,230,255)); f=ola(f,1660,24,84,(18,40,98),2.2,(80,124,196)); f=ola(f,1780,22,100,(13,30,78),.3,(52,88,158))
vineta(f,.5); f=texto(f,"DOS HORAS EN",95,78); f=texto(f,"AGUA HELADA",188,86,(120,215,255)); cv2.imwrite('e2.jpg',np.clip(f,0,255),[1,93])
a,b=[cv2.resize(cv2.imread(x),(540,960),interpolation=cv2.INTER_AREA) for x in('e1.jpg','e2.jpg')]; cv2.imwrite('ee.jpg',np.hstack([a,b]))
