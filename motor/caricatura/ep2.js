// Capítulo 2: no hay GTA 6 para PC, así que el jugador lo corre en una tostadora, una prueba de embarazo y una calculadora. Beto lo sufre.
const K={s2:JOBT.s2,s3:JOBT.s3,s4:JOBT.s4,s5:JOBT.s5,fin:JOBT.fin};
const paso=(t,v,a)=>{const s=Math.sin(t*v);return{pi:[s*a,-Math.max(0,-s)*a*1.1],pd:[-s*a,-Math.max(0,s)*a*1.1],bi:[-s*a,.5],bd:[s*a,.5]}};
const oc=document.createElement('canvas'),ox=oc.getContext('2d');
function brillo(x,y,r){if(r<2)return;forma(()=>{c.moveTo(x,y-r);c.quadraticCurveTo(x,y,x+r,y);c.quadraticCurveTo(x,y,x,y+r);c.quadraticCurveTo(x,y,x-r,y);c.quadraticCurveTo(x,y,x,y-r)},'#fff6a8',6)}
function mundo(t,u,o){ciudad(u*260+200,u);
 caja(600,800,410,190,24,'#ff4d8d',10);texto('¡YA SALIÓ',805,880,62,'#fff',.16);texto('GTA 6!',805,955,66,'#ffd23e',.16);
 sombra(400,1480,125);const p=o.pose?{bi:[2.5+Math.sin(u*14)*.15,.3],bd:[-2.5-Math.sin(u*14)*.15,-.3],pi:[.25,0],pd:[-.25,0]}:paso(u,9,.6);
 persona(Object.assign({q:'beto',x:400,y:1480-(o.pose?Math.abs(Math.sin(u*7))*26:Math.abs(Math.sin(u*9))*12),s:1.18,...p,boca:boca(0,t)},o.cara||{}));
 if(o.pose)for(let i=0;i<4;i++){const k=(u*1.3+i/4)%1;brillo(200+azar(i)*420,760+azar(i+5)*320-k*120,30*Math.sin(k*Math.PI))}}
function ventana(X,Y,w,h,f){con(()=>{c.beginPath();c.rect(X,Y,w,h);c.clip();const s=w/1080,y0=1590-h/s;c.translate(X,Y-y0*s);c.scale(s,s);f()})}
function pix(X,Y,w,h,n,filt,tinte){const a=Math.max(2,Math.round(w/n)),b=Math.max(2,Math.round(h/n));oc.width=a;oc.height=b;ox.drawImage(cv,X,Y,w,h,0,0,a,b);
 con(()=>{c.setTransform(1,0,0,1,0,0);c.imageSmoothingEnabled=false;if(filt)c.filter=filt;c.drawImage(oc,0,0,a,b,X,Y,w,h);c.filter='none';if(tinte){c.globalCompositeOperation='multiply';c.fillStyle=tinte;c.fillRect(X,Y,w,h)}})}
function cuarto(col,piso,yp){c.fillStyle=col;c.fillRect(0,0,W,H);c.fillStyle='rgba(255,255,255,.16)';for(let i=0;i<8;i++)for(let j=0;j<14;j++)if((i+j)%2)c.fillRect(i*140,j*140,140,140);c.fillStyle=piso;c.fillRect(0,yp,W,H);c.fillStyle='rgba(0,0,0,.18)';c.fillRect(0,yp,W,22)}
function escena1(t){const z=1.06-.06*sua(pr(t,0,K.s2));con(()=>{c.translate(W/2,1150);c.scale(z,z);c.translate(-W/2,-1150);mundo(t,t,{pose:true,cara:{fel:-1.4,ojo:[.4,-.2],ceja:.3}})})}
function escena2(t){const a=K.s2,b=K.s3,u=Math.floor(t*3)/3,pan=sal(pr(t,b-.8,b-.55));cuarto('#7fc8b8','#c47a4c',1600);
 for(const X of[230,590]){caja(X,600-pan*270,260,240,40,'#d98f45',9);caja(X+22,622-pan*270,216,190,30,'#f3cf8f',0)}
 caja(80,560,920,1080,130,'#cdd6de',10);caja(120,595,840,34,17,'rgba(255,255,255,.55)',0);for(const X of[220,580])caja(X,575,280,38,19,INK,0);
 caja(140,660,800,700,40,'#111',10);ventana(160,680,760,660,()=>mundo(t,u,{cara:{susto:.55,ojo:[Math.sin(u*4),0],ceja:-.4,fel:.4}}));caja(160,680,760,660,24,null,8);
 texto('TOSTADORA',540,1475,86,'#fff',.18);golpe(540,560,pr(t,b-.82,b-.6),.8);menos('−57 FPS',pr(t,a+.55,b+.05),1760)}
function escena3(t){const a=K.s3,b=K.s4,u=Math.floor(t*4)/4;cuarto('#f4b6c8','#e7e2ee',1700);
 caja(250,480,580,1500,290,'#fafafa',10);caja(250,1490,580,500,[0,0,290,290],'#ff7fb0',10);for(let i=0;i<5;i++)caja(280,1540+i*70,520,22,11,'rgba(0,0,0,.12)',0);
 caja(300,620,480,600,40,'#333',10);ventana(320,640,440,560,()=>mundo(t,u,{cara:{parp:.45,fel:1,ceja:-.2,ojo:[.3,.2]}}));pix(320,640,440,560,13,'grayscale(1) contrast(1.3)');caja(320,640,440,560,20,null,8);
 texto('PRUEBA DE',540,1310,66,'#ff4d8d',.16);texto('EMBARAZO',540,1392,74,'#ff4d8d',.16);menos('−colores',pr(t,a+.5,b+.05),1760)}
const TECLAS='789÷456×123−0.=+C%√M';
function calc(t,u,n,cara){c.fillStyle='#8f5b46';c.fillRect(0,0,W,H);c.fillStyle='#7a4a38';for(let i=0;i<14;i++)c.fillRect(0,i*150+40,W,6);
 caja(150,480,780,1380,80,'#3d3f4a',10);caja(200,540,680,440,30,'#22242b',0);
 ventana(230,570,620,380,()=>mundo(t,u,{cara}));pix(230,570,620,380,n,'grayscale(1) contrast(1.6) brightness(1.15)','#a9c48e');caja(230,570,620,380,16,null,8);
 for(let j=0;j<5;j++)for(let i=0;i<4;i++){caja(215+i*165,1020+j*160,135,125,26,i==3?'#ff9f43':'#e8e8ee',8);c.font='64px Pop';c.textAlign='center';c.fillStyle=INK;c.fillText(TECLAS[j*4+i],282+i*165,1105+j*160)}}
function escena4(t){const a=K.s4,b=K.s5;calc(t,Math.floor(t*2)/2,40,{fel:1,parp:.3});golpe(540,760,pr(t,a,a+.2),.9);menos('−Beto',pr(t,a+.45,b+.05),1180)}
function escena5(t){const a=K.s5,f=K.fin;if(t>=f){calc(t,Math.floor(t*2)/2,9,{fel:1,parp:.45,ceja:-.3,ojo:[.9,0]});return}
 con(()=>{const z=1+.08*sua(pr(t,a,f));c.translate(W/2,1100);c.scale(z,z);c.translate(-W/2,-1100);c.fillStyle='#2a1f3d';c.fillRect(0,0,W,H);
  caja(50,640,240,600,24,'#1b1b24',10);for(let i=0;i<3;i++){c.fillStyle=`hsl(${(t*200+i*120)%360},90%,60%)`;c.beginPath();c.arc(170,770+i*160,55,0,7);c.fill()}
  caja(480,560,560,390,24,'#111',10);caja(505,585,510,340,10,'#3a0f1a',0);texto('GTA 6 PC',760,725,72,'#fff',.14);texto('PRÓXIMAMENTE',760,830,58,'#ff4d5e',.14);caja(730,950,60,110,0,'#222',8);caja(630,1050,260,30,10,'#222',8);
  caja(-20,1250,W+40,60,10,'#6b4a3a',10);c.fillStyle='#4a3328';c.fillRect(0,1310,W,H);caja(860,1130,150,125,16,'#3d3f4a',7);caja(878,1145,114,45,6,'#a9c48e',0);
  const ll=Math.sin(t*20);persona({q:'jug',x:360,y:1720,s:1.2,fel:1.4,parp:.35,ceja:-1,boca:.35+.25*Math.abs(ll),sq:1+.03*ll,bi:[2.6,1.3],bd:[-2.6,-1.3],cab:.1+.04*ll,ojo:[.6,.4]});
  for(let i=0;i<6;i++){const k=(t*1.8+i/6)%1;elip(390+(i%2?55:-30)+k*(i%2?40:-40),1000+k*260,12,18,'#7fd4ff',4)}});
 menos('−1 PC gamer',pr(t,a+.5,f),540)}
function cuadro(t){c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.filter='none';c.globalCompositeOperation='source-over';
 if(t<K.s2)escena1(t);else if(t<K.s3)escena2(t);else if(t<K.s4)escena3(t);else if(t<K.s5)escena4(t);else escena5(t);
 for(const s of[K.s2,K.s3,K.s4,K.s5]){const k=pr(t,s,s+.15);if(k>0&&k<1){c.fillStyle=`rgba(255,255,255,${.55*(1-k)})`;c.fillRect(0,0,W,H)}}
 texto('la vida de un NPC',W/2,270,78,'#fff',.2);subtitulos(t)}
