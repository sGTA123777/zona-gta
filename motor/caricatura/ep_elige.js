// "Elige el correcto": dos dibujos que solo cambian en un color y una lupa que lo enseña un instante. Bucle perfecto de D segundos.
const O=JOBT,COLS=[O.col1,O.col2];
const AX=0,AY=640,AW=1080,AH=900; // zona de la escena que se usa
function hoja(fn){const k=document.createElement('canvas');k.width=AW;k.height=AH;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;fn();k.getContext('2d').drawImage(cv,AX,AY,AW,AH,0,0,AW,AH);return k}
function billete(x,y,r,s=1){con(()=>{c.translate(x,y);c.rotate(r);c.scale(s,s);caja(-46,-24,92,48,6,'#7fd38a',7);elip(0,0,14,14,'#d8f5d2',5)})}
function escena(col){if(O.escena=='semaforo')return semaforo(col);ciudad(260,.4);sombra(660,1440,380);carro(650,1440,1.05,.6,{col,jug:true});
 con(()=>{c.translate(560,1092);c.rotate(-.12);forma(()=>{c.moveTo(-88,0);c.bezierCurveTo(-130,-130,-60,-160,-34,-176);c.lineTo(34,-176);c.bezierCurveTo(60,-160,130,-130,88,0);c.closePath()},'#d9b98a');caja(-46,-190,92,26,10,'#a8794c',8);texto('$',0,-46,96,'#3f9b57',.12)});
 billete(400,930,-.5);billete(300,1010,.4,.9);billete(700,880,.3,.95);billete(880,960,-.3,.9);
 polvo(255,1440,.3,.9);persona({q:'beto',x:150,y:1490,s:.92,zap:false,roto:2,boca:.9,susto:.5,ceja:.8,ojo:[1,-.1],pi:[.9,-.5],pd:[-.8,-.7],bi:[2.3,.4],bd:[1.5,.5],rot:.12})}
// 85a: semáforo. Solo cambia el color del foco de en medio; Beto cruza la cebra frente al carro del jugador.
function semaforo(col){ciudad(520,.4);c.fillStyle='#fff';for(let i=0;i<6;i++)c.fillRect(330+i*120,1360,70,180);
 sombra(270,1520,330);carro(270,1520,.82,.3,{col:'#ff5b7f',jug:true});
 caja(905,900,34,640,10,'#7b7387',8);caja(842,740,160,330,30,'#3b3346',10);caja(830,722,184,30,12,'#3b3346',9);
 elip(922,800,44,44,'#6a5a6f',8);elip(922,906,52,52,col,9);elip(922,1012,44,44,'#6a5a6f',8);
 c.fillStyle='rgba(255,255,255,.55)';c.beginPath();c.arc(906,890,13,0,7);c.fill();
 persona({q:'beto',x:600,y:1500,s:.86,zap:false,boca:.9,susto:.6,ceja:.8,ojo:[-1,-.1],pi:[.9,-.5],pd:[-.8,-.7],bi:[2.3,.4],bd:[1.5,.5],rot:-.06})}
let H1,H2,HC,HS;
function preparar(){H1=hoja(()=>escena(COLS[0]));H2=hoja(()=>escena(COLS[1]));HC=O.correcto==1?H1:H2;HS=document.createElement('canvas');HS.width=AW;HS.height=AH;const g=HS.getContext('2d');g.drawImage(HC,0,0);const d=g.getImageData(0,0,AW,AH),p=d.data;
 for(let i=0;i<p.length;i+=4){const ink=p[i]<62&&p[i+1]<48&&p[i+2]<70,v=ink?72:250;p[i]=v;p[i+1]=v-(ink?6:4);p[i+2]=v-(ink?0:12)}g.putImageData(d,0,0)}
// Recorrido: [segundo, x, y] en la zona de la escena. Cerca del segundo 4 cruza el carro rápido: ahí está la respuesta.
const R=O.ruta;
function lupa(t){let i=0;while(i<R.length-2&&t>=R[i+1][0])i++;const a=R[i],b=R[i+1],k=sua(pr(t,a[0],b[0]));return[mix(a[1],b[1],k),mix(a[2],b[2],k)]}
function cuadro(t){if(!H1)preparar();t=t%D;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
 c.fillStyle='#ffd84a';c.fillRect(0,0,W,H);c.fillStyle='rgba(255,255,255,.22)';for(let i=0;i<14;i++){c.beginPath();c.moveTo(-300+i*180,0);c.lineTo(-210+i*180,0);c.lineTo(-810+i*180,H);c.lineTo(-900+i*180,H);c.fill()}
 texto('¿Cuál es el correcto?',W/2,235,84,'#fff',.2);
 [[H1,30,O.boton1,'1'],[H2,555,O.boton2,'2']].forEach(([h,x,q,n],i)=>{const y=280,w=495,a=w*AH/AW;con(()=>{caja(x,y,w,a,26,'#fff',14);c.beginPath();c.roundRect(x+3,y+3,w-6,a-6,22);c.clip();c.drawImage(h,x,y,w,a)});
  const z=1+.09*Math.sin(t/D*Math.PI*2*6+i*Math.PI);con(()=>{c.translate(x+w/2,y+a+14);c.scale(z,z);elip(0,0,54,54,q,11);texto(n,0,25,70,'#fff',.16)})});
 const px=40,py=830,pw=1000,pa=pw*AH/AW,s=pw/AW;con(()=>{c.shadowColor='rgba(60,30,0,.4)';c.shadowBlur=40;c.shadowOffsetY=16;c.fillStyle='#fffdf0';c.beginPath();c.roundRect(px-14,py-14,pw+28,pa+28,14);c.fill()});c.drawImage(HS,px,py,pw,pa);
 const[lx,ly]=lupa(t),X=px+lx*s,Y=py+ly*s,r=O.radio;
 con(()=>{c.translate(X,Y);c.rotate(-.72);c.shadowColor='rgba(40,20,0,.35)';c.shadowBlur=26;c.shadowOffsetY=20;caja(-27,r+6,54,300,24,'#e2433f',11)});
 con(()=>{c.beginPath();c.arc(X,Y,r,0,7);c.fillStyle='#fff';c.fill();c.clip();c.beginPath();c.rect(px,py,pw,pa);c.clip();c.drawImage(HC,px,py,pw,pa)});
 c.beginPath();c.arc(X,Y,r,0,7);c.lineWidth=38;c.strokeStyle=INK;c.stroke();c.lineWidth=20;c.strokeStyle='#f4f0ff';c.stroke();c.lineWidth=12;c.strokeStyle='rgba(255,255,255,.75)';c.beginPath();c.arc(X,Y,r-30,3.5,4.4);c.stroke()}
