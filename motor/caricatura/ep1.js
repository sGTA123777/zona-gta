// Capítulo 1: Beto intenta llegar al trabajo.
const K={s1:0,rob1:JOBT.rob1,s2:JOBT.s2,rob2:JOBT.rob2,s3:JOBT.s3,rob3:JOBT.rob3,s4:JOBT.s4,llega:JOBT.llega,rob4:JOBT.rob4,s5:JOBT.s5,rob5:JOBT.rob5,s6:JOBT.s6};
const paso=(t,v,a)=>{const s=Math.sin(t*v);return{pi:[s*a,-Math.max(0,-s)*a*1.1],pd:[-s*a,-Math.max(0,s)*a*1.1],bi:[-s*a,.5],bd:[s*a,.5]}};
function escena1(t){const r=K.rob1,h=r+.22;con(()=>{const z=1.12-.12*sua(pr(t,0,1.6));c.translate(W/2,1100);c.scale(z,z);c.translate(-W/2,-1100);tiembla(t,h,h+.35,26);tiembla(t,h+.95,h+1.6,34);ciudad(0,t);
  const ida=ent(pr(t,h+.3,h+.85)),cx=590+ida*1500;sombra(cx,1440,370);carro(cx,1440-Math.abs(Math.sin(t*16))*(t<h?0:6),1.12,ida*30,{mono:true,jug:t>h+.18,rot:-ida*.12});polvo(430,1430,pr(t,h+.3,h+.95),1.3);
  if(t<h){const br=Math.abs(Math.sin(t*9));sombra(300,1480,110);persona({q:'beto',x:300,y:1480-br*34,s:1.18,sq:1+.05*Math.sin(t*18),bi:[2.55+Math.sin(t*18)*.2,.3],bd:[-2.55-Math.sin(t*18)*.2,-.3],boca:Math.max(boca(0,t),t>.1?.12:0),fel:-1.4,ojo:[.7,-.1],parp:t<r?0:0,susto:t>r+.05?1:.15,cab:Math.sin(t*9)*.08});
   if(t>r){const k=ent(pr(t,r,h));persona({q:'jug',x:-420+k*560,y:1480,s:1.18,rot:.25,...paso(t,34,1),bi:[1.4,.1]})}
  }else{const k=pr(t,h,h+.75),x=300+sal(k)*-20,y=1480-Math.sin(k*Math.PI)*430;if(k<1)persona({q:'beto',x:x+k*180,y,s:1.18,rot:-k*Math.PI*1.5,susto:1,boca:.9,bi:[2.2,.6],bd:[-2.2,-.6],pi:[.9,.3],pd:[-.9,-.3]});
   else{persona({q:'beto',x:460,y:1690,s:1.18,rot:-Math.PI/2+.06,susto:t>h+.98?1:.2,boca:0,fel:1,ojo:[.9,.5],bi:[.4,.3],bd:[-.5,-.2]})}
   if(t<h+.3)persona({q:'jug',x:140+pr(t,h,h+.16)*300,y:1480-Math.sin(pr(t,h,h+.2)*3.1)*150,s:1.18*(1-pr(t,h+.12,h+.28)*.7),rot:.3,bi:[1.6,0]})}
  golpe(330,1180,pr(t,h-.03,h+.2))});
  const b=pr(t,h+.95,h+1.5);if(b>0&&b<1){c.fillStyle=`rgba(255,170,60,${.85*(1-b)})`;c.fillRect(0,0,W,H);golpe(1010,960,b,2)}
  const l=pr(t,h+1.05,h+2);if(l>0)llanta(1150-l*640,1560-Math.abs(Math.cos(l*8))*330*(1-l),78,-l*14);menos('−1 carro',pr(t,h+1,K.s2+.05))}
function rodando(t,a,r,fin,tipo){const u=t-a,vel=tipo=='bici'?760:640,sc=u*vel+600;con(()=>{tiembla(t,r,r+.4,24);ciudad(sc,t,tipo=='bici'?['#2f4aa8','#ff8f7a','#ffd98a']:['#3a2a78','#ff5f7e','#ffab5e']);sombra(500,1480,220);
  const col=t>=r,k=pr(t,r,r+.7),px=500+(col?sal(pr(t,r+.25,r+.9))*900:0),g=t*14,q=col?'jug':'beto';
  const mont=(o)=>{if(tipo=='bici'){const ph=t*11;bici(px,1470,1.05,g);persona({x:px-48,y:1400+Math.sin(t*22)*5,s:1.02,rot:.14,pi:[.9+Math.sin(ph)*.35,-1.05-Math.cos(ph)*.3],pd:[.9-Math.sin(ph)*.35,-1.05+Math.cos(ph)*.3],bi:[1.15,.35],bd:[1.3,.3],...o})}
   else{patineta(px,1476,1.15,Math.sin(t*20)*.02);persona({x:px,y:1408,s:1.06,rot:.05*Math.sin(t*9),pi:[.42,-.25],pd:[-.42,.25],bi:[1.5+Math.sin(t*13)*.25,.2],bd:[-1.5+Math.sin(t*13)*.25,-.2],...o})}};
  if(!col){const s=t>r-.16;mont({q:'beto',boca:boca(0,t),susto:s?1:0,ojo:s?[-1,0]:[tipo=='bici'?.7:Math.sin(u*5)*1,0],ceja:-.35,fel:tipo=='bici'?-.7:.5,roto:tipo=='bici'?1:1});
   const j=ent(pr(t,r-.26,r));if(j>0)persona({q:'jug',x:-300+j*640,y:1330,s:1.08,rot:-1.1,pi:[1.5,0],pd:[1.2,-.4],bi:[-.8,0],bd:[-1.4,0]})}
  else{mont({q:'jug',ojo:[.8,0],roto:0});persona({q:'beto',x:540+k*160,y:1400-Math.sin(k*2.6)*560+k*k*700,s:1.06,rot:k*9,susto:1,boca:1,bi:[2.4,.4],bd:[-2.4,-.4],pi:[1,.2],pd:[-1,-.2],roto:1})}
  golpe(480,1090,pr(t,r-.02,r+.2));rayas(t,col?20:9)});menos(tipo=='bici'?'−1 bici':'−1 patineta',pr(t,r+.18,fin+.05))}
function escena4(t){const L=K.llega,r=K.rob4,quieto=t>L+.3,u=Math.min(t,L+.3)-K.s4,z=1+.42*sua(pr(t,L+.35,L+.75))-.42*sal(pr(t,r,r+.12));con(()=>{c.translate(W/2,1180);c.scale(z,z);c.translate(-W/2,-1180);tiembla(t,r,r+.4,20);ciudad(u*330+300,t,['#3b6fc4','#ffa98c','#ffe3a0']);
  const p=quieto?{pi:[.12,0],pd:[-.12,0],bi:[.25,.2],bd:[-.25,-.2]}:paso(t,9,.62),des=t>r+.16;sombra(400,1480,115);
  const mira=sua(pr(t,L+.25,L+.4)),abajo=pr(t,L+.72,L+.85);
  if(t<r||des)persona({q:'beto',x:400,y:1480-(quieto?0:Math.abs(Math.sin(t*9))*14),s:1.18,...p,boca:boca(0,t),parp:quieto?(des?.45:0):.42,ceja:quieto?0:-.5,fel:quieto?1:-1.3,ojo:des?[0,.1]:[mira,abajo*.9],susto:quieto&&!des?.45*mira+.4*abajo:0,zap:!des,roto:2,cab:quieto?0:Math.sin(t*9)*.05});
  if(t>L&&t<r){const k=sal(pr(t,L,L+.35));sombra(1300-k*560,1480,115);persona({q:'jug',x:1300-k*560,y:1480,s:1.18,dir:-1,...(k<1?paso(t,20,.7):{}),ojo:[.8,abajo*.95],cab:abajo*.12})}
  if(t>=r&&t<r+.2){for(let i=0;i<4;i++)golpe(330+i*110,1220+Math.sin(i*2+t*60)*90,.3+i*.1,.7)}polvo(470,1470,pr(t,r+.05,r+.75),1.4);
  if(des&&t<r+.6){const k=pr(t,r+.16,r+.6);persona({q:'jug',x:620+k*900,y:1480,s:1.18,rot:.2,...paso(t,40,1)})}});menos('−1 zapatos',pr(t,r+.2,K.s5+.05))}
function oficina(t){const g=c.createLinearGradient(0,0,0,1400);g.addColorStop(0,'#5fb7b0');g.addColorStop(1,'#a8e0cf');c.fillStyle=g;c.fillRect(0,0,W,H);
 caja(610,500,360,400,14,'#ffb27a',14);c.save();c.beginPath();c.rect(618,508,344,384);c.clip();c.fillStyle='#ff7f8f';c.fillRect(610,740,370,170);c.fillStyle='#6b3f86';for(let i=0;i<5;i++)c.fillRect(620+i*74,900-120-azar(i)*150,60,300);c.restore();forma(()=>{c.moveTo(790,500);c.lineTo(790,900);c.moveTo(610,700);c.lineTo(970,700)},null,11);
 caja(110,610,360,200,10,'#fff6df');texto('EMPLEADO',290,680,46,'#ff5b7f',.12);texto('DEL MES',290,732,46,'#ff5b7f',.12);c.font='34px Pop';c.fillStyle=INK;c.fillText('(nadie)',290,784);
 c.fillStyle='#8f5b46';c.fillRect(0,1300,W,H);c.fillStyle='#6f4335';c.fillRect(0,1300,W,20);for(let i=0;i<8;i++)c.fillRect(0,1390+i*80,W,5)}
const silla=(x,y,rot=0)=>con(()=>{c.translate(x,y);c.rotate(rot);forma(()=>{c.moveTo(0,-90);c.lineTo(0,-20);c.moveTo(-80,-10);c.lineTo(0,-34);c.lineTo(80,-10)},null,20);for(const X of[-80,0,80])elip(X,2,15,15,'#555',7);caja(-110,-140,220,54,24,'#c63d4c');caja(-118,-440,236,290,44,'#c63d4c')});
function escritorio(){caja(480,1190,620,64,12,'#c47a4c');caja(520,1250,560,330,8,'#a9623b');caja(850,1290,190,80,10,'#c47a4c',8);elip(945,1330,14,10,'#ffd86b',6);caja(560,1130,120,62,8,'#fff',7);forma(()=>{c.moveTo(580,1152);c.lineTo(650,1152);c.moveTo(580,1170);c.lineTo(630,1170)},null,5);caja(960,1110,70,82,10,'#ffe27a',8);forma(()=>c.arc(1034,1150,22,-1.4,1.4),null,10)}
function escena56(t){const r=K.rob5,f=K.s6,z=t>f?mix(1,1.15,sua(pr(t,f,f+.5))):1;con(()=>{c.translate(330,1160);c.scale(z,z);c.translate(-330,-1160);tiembla(t,K.s5+.05,K.s5+1.2,9);tiembla(t,r,r+.45,28);oficina(t);
  const b=boca(1,t);
  if(t<r){silla(800,1560);persona({q:'jefe',x:800,y:1560-(b*16),s:1.14,sinpiernas:true,bi:[1.5+b*.5,.5],bd:[-1.6-b*.6,-.5],boca:b,ceja:1,enojo:true,ojo:[-.9,.1],cab:Math.sin(t*30)*.03*b,sq:1+b*.05,susto:t>r-.12?1:0})}
  else{const k=pr(t,r,r+.95),s=ent(pr(t,r+.12,r+.6));if(s<1){silla(800+s*600,1560,.1);persona({q:'jug',x:800+s*600,y:1480,s:1.1,pi:[1.3,-1],pd:[1.2,-.9],bi:[1.4,0],ojo:[.8,0]})}
   if(k<1)con(()=>{c.beginPath();c.rect(-W,-H,W*3,H+(k>.5?1230:3000));c.clip();persona({q:'jefe',x:800-k*40,y:1500-Math.sin(k*3.14)*640+k*260,s:1.1,rot:-k*6.3,sinpiernas:k>.72,susto:1,boca:.9,bi:[2.4,.3],bd:[-2.4,-.3]});});
   else{const a=reb(pr(t,r+1.15,r+1.6));con(()=>{c.beginPath();c.rect(-W,-H,W*3,H+1230);c.clip();persona({q:'jefe',x:810,y:1880-a*265,s:1.1,sinpiernas:true,susto:.9,boca:0,fel:1,ojo:[-.9,-.1],cab:.12})})}}
  escritorio();golpe(800,1020,pr(t,r-.02,r+.2),1.2);
  if(t>r-.2&&t<r){const k=ent(pr(t,r-.2,r));persona({q:'jug',x:1400-k*470,y:1330,s:1.1,dir:-1,rot:-.9,pi:[1.5,0],pd:[1.2,-.3]})}
  sombra(265,1580,115);const cam=pr(t,f+.05,f+.2);persona({q:'beto',x:265,y:1580,s:1.18,zap:false,roto:2,boca:boca(0,t),parp:t>r&&t<f?.1:.45,susto:t>r&&t<r+1?.7:0,fel:1,ceja:-.3,ojo:[.8*(1-cam),t>r&&t<r+.6?-.7:.1],bi:[.18,.1],bd:[-.18,-.1],cab:-.04+cam*.06,sq:t<K.s5+1.3?1-b*.05:1})});
 menos('−1 jefe',pr(t,r+.25,f+.1),500)}
function cuadro(t){c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;if(t<K.s2)escena1(t);else if(t<K.s3)rodando(t,K.s2,K.rob2,K.s3,'bici');else if(t<K.s4)rodando(t,K.s3,K.rob3,K.s4,'pat');else if(t<K.s5)escena4(t);else escena56(t);
 texto('la vida de un NPC',W/2,270,78,'#fff',.2);subtitulos(t)}
