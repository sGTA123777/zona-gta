import cv2,numpy as np,glob,os
im=cv2.imread("base.png"); a=cv2.imread("m_isnet.png",0)
H,W=a.shape
# brazo de Jason: grabcut solo ahí
x0,y0,x1,y1=1040,700,1360,1080; sub=im[y0:y1,x0:x1]; m=np.full(sub.shape[:2],cv2.GC_PR_BGD,np.uint8); s=a[y0:y1,x0:x1]
m[s>90]=cv2.GC_PR_FGD; m[s>225]=cv2.GC_FGD; m[s<12]=cv2.GC_BGD
arm=np.array([[1110,770],[1180,740],[1270,775],[1305,850],[1312,940],[1290,1030],[1240,1035],[1160,1000],[1100,930],[1085,880]])-[x0,y0]
t=np.zeros_like(m); cv2.fillPoly(t,[arm],1); m[t>0]=cv2.GC_FGD
b,f=np.zeros((1,65)),np.zeros((1,65)); cv2.grabCut(sub,m,None,b,f,4,cv2.GC_INIT_WITH_MASK)
g=np.where((m==1)|(m==3),255,0).astype(np.uint8); g=cv2.GaussianBlur(cv2.medianBlur(g,7),(0,0),1.2); a[y0:y1,x0:x1]=np.maximum(np.where(s>130,s,0),g)
a=np.clip((a.astype(np.float32)-110)/110*255,0,255).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats((a>20).astype(np.uint8)); 
for i in range(1,n):
    if st[i,4]<20000: a[l==i]=0
for p in ([(0,1330),(108,1345),(150,1388),(212,1437),(246,1439),(290,1413),(340,1406),(362,1386),(368,1358),(394,1358),(384,1480),(386,1560),(360,1608),(0,1608)],
  [(1300,800),(1330,815),(1346,858),(1345,872),(1341,900),(1350,940),(1356,962),(1318,962),(1321,900),(1317,850)],
  [(1650,588),(1658,600),(1692,690),(1716,782),(1692,766),(1655,742),(1641,700),(1630,656),(1647,638)]):
    e=np.zeros((H,W),np.uint8); cv2.fillPoly(e,[np.array(p)],255); e=cv2.GaussianBlur(e,(0,0),1); a=(a*(1-e/255.)).astype(np.uint8)
e=np.zeros((H,W),np.uint8); cv2.fillPoly(e,[np.array([(1490,640),(1580,692),(1650,762),(1640,785),(1520,800),(1475,800)])],255); cv2.fillPoly(e,[np.array([(1795,842),(1900,838),(1880,868),(1838,884),(1800,896)])],255); a=np.maximum(a,cv2.GaussianBlur(e,(0,0),1.2))
def poly(ps):
    z=np.zeros((H,W),np.uint8)
    for p in ps: cv2.fillPoly(z,[np.array(p)],255)
    return cv2.GaussianBlur(z,(0,0),1.6).astype(np.float32)[...,None]/255
MJ=poly([[(478,284),(560,273),(650,268),(745,266),(770,290),(793,345),(800,400),(804,470),(803,540),(790,568),(750,572),(700,556),(612,519),(577,515),(520,465),(480,400),(450,342),(452,318),(468,296)],[(787,325),(830,345),(851,375),(795,352)]])
q=[(488,532),(560,527),(620,520),(626,560),(621,620),(606,650),(612,700),(622,747),(592,722),(550,662),(503,622),(498,592),(508,560)]
ML=poly([[(x+1032,y) for x,y in q]])
def tinte(o,M,col,g,k):
    L=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    L=np.clip(L**g*k,0,1)[...,None]; c=np.array(col,np.float32)
    n=np.where(L<.5,c*L*2,c+(255-c)*(L-.5)*2); return (o*(1-M)+n*M).astype(np.uint8)
AZ=(205,95,20); RO=(38,28,205)
def var(j,l): o=tinte(im,MJ,j,.62,1.0); return tinte(o,ML,l,.8,1.05)
B=var(AZ,RO); A=B.copy()
# tercera diferencia: sin reloj en la falsa
wm=poly([[(1166,722),(1180,716),(1262,690),(1286,682),(1296,700),(1296,740),(1250,775),(1200,782),(1166,755)]])
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); d=cv2.GaussianBlur(((hsv<78)*255).astype(np.uint8),(0,0),1.5).astype(np.float32)[...,None]/255
A=tinte(A,wm*d,(38,160,215),.6,1.6)
BM=poly([[(155,1252),(275,1272),(303,1245),(322,1289),(299,1317),(172,1283)]])
B=tinte(B,BM,(48,44,190),1.05,.92)
np.savez_compressed("figs.npz",A=A,B=B,a=a)
o=[]
for v in(A,B):
    k=a[...,None]/255.; o.append(cv2.resize((v*k+np.array([255,0,255])*(1-k)).astype(np.uint8),None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
cv2.imwrite("ab.jpg",np.hstack(o))
