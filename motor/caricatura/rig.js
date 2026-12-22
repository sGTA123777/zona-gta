// Personajes y fondos propios. Origen de cada persona = sus pies. Alto aprox. 640 a escala 1.
const cv=document.querySelector('canvas'),c=cv.getContext('2d'),W=1080,H=1920,INK='#21122b';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,pr=(t,a,b)=>cl((t-a)/(b-a));
const sal=k=>1-Math.pow(1-k,3),ent=k=>k*k*k,sua=k=>k*k*(3-2*k),reb=k=>k<=0?0:k>=1?1:1+Math.pow(2,-10*k)*Math.sin((k*10-.75)*2.094);
const azar=n=>{const x=Math.sin(n*127.1)*43758.5;return x-Math.floor(x)};
const boca=(f,t)=>BOCA[f][Math.round(t*30)]||0;
function con(f){c.save();f();c.restore()}
function forma(fn,fill,lw=9){c.beginPath();fn();if(fill){c.fillStyle=fill;c.fill()}if(lw){c.lineWidth=lw;c.strokeStyle=INK;c.lineJoin='round';c.lineCap='round';c.stroke()}}
const elip=(x,y,a,b,f,lw=9,r=0)=>forma(()=>c.ellipse(x,y,a,b,r,0,7),f,lw);
const caja=(x,y,w,h,r,f,lw=9)=>forma(()=>c.roundRect(x,y,w,h,r),f,lw);
function miembro(x,y,l1,a1,l2,a2,g,col,col2){ // articulado; ángulo 0 = hacia abajo
  const ex=x+Math.sin(a1)*l1,ey=y+Math.cos(a1)*l1,fx=ex+Math.sin(a1+a2)*l2,fy=ey+Math.cos(a1+a2)*l2;
  c.lineCap='round';c.lineJoin='round';
  c.beginPath();c.moveTo(x,y);c.lineTo(ex,ey);c.lineTo(fx,fy);c.lineWidth=g+17;c.strokeStyle=INK;c.stroke();
  c.lineWidth=g;c.strokeStyle=col2||col;c.stroke();
  c.beginPath();c.moveTo(x,y);c.lineTo(ex,ey);c.strokeStyle=col;c.stroke();return[fx,fy]}
const TIPOS={beto:{piel:'#d99a6c',ropa:'#8fd0ee',pant:'#4a5a8c',zap:'#7a3f24',an:88},jug:{piel:'#2b2b35',ropa:'#3a3a48',pant:'#23232c',zap:'#e8e8ee',an:92},jefe:{piel:'#e6ac84',ropa:'#f6f1e4',pant:'#6b5340',zap:'#33241c',an:140}};
function persona(o){const k=TIPOS[o.q],p=Object.assign({x:0,y:0,s:1,dir:1,rot:0,bi:[.25,.2],bd:[-.25,-.2],pi:[.12,0],pd:[-.12,0],boca:0,ojo:[0,0],parp:0,susto:0,ceja:0,cab:0,sq:1,zap:true,roto:0},o),an=k.an;
 con(()=>{c.translate(p.x,p.y);c.scale(p.s*p.dir/Math.sqrt(p.sq),p.s*p.sq);c.translate(0,-300);c.rotate(p.rot);c.translate(0,300);
  const hip=-165,hom=-335;
  const pie=(P,a)=>con(()=>{c.translate(P[0],P[1]);c.rotate(-a*.6);if(p.zap){forma(()=>{c.moveTo(-26,-20);c.lineTo(18,-20);c.quadraticCurveTo(62,-8,60,22);c.lineTo(-30,22);c.closePath()},k.zap)}else{forma(()=>{c.moveTo(-22,-20);c.lineTo(16,-18);c.quadraticCurveTo(56,-6,54,22);c.lineTo(-24,22);c.closePath()},'#fff');elip(46,12,10,9,k.piel,5)}});
  const brazo=(x,a)=>{const m=miembro(x,hom+22,88,a[0],82,a[1],38,k.ropa,p.q=='jug'?k.ropa:k.piel);elip(m[0],m[1],25,25,p.q=='jug'?'#e8e8ee':k.piel,8)};
  brazo(-an*.72,p.bd);
  if(!p.sinpiernas){pie(miembro(-an*.38,hip,76,p.pd[0],70,p.pd[1],46,k.pant),p.pd[0]+p.pd[1]);pie(miembro(an*.38,hip,76,p.pi[0],70,p.pi[1],46,k.pant),p.pi[0]+p.pi[1])}
  forma(()=>{c.moveTo(-an*.8,hom);c.quadraticCurveTo(-an*1.12,-240,-an*.86,hip+12);c.lineTo(an*.86,hip+12);c.quadraticCurveTo(an*1.12,-240,an*.8,hom);c.quadraticCurveTo(0,hom-34,-an*.8,hom)},k.ropa);
  c.save();c.beginPath();c.moveTo(-an*.8,hom);c.quadraticCurveTo(-an*1.12,-240,-an*.86,hip+12);c.lineTo(-an*.4,hip+12);c.quadraticCurveTo(-an*.66,-240,-an*.45,hom);c.fillStyle='rgba(33,18,43,.13)';c.fill();c.restore();
  if(p.q=='beto'){forma(()=>{c.moveTo(-12,hom-8);c.lineTo(14,hom-8);c.lineTo(20+p.sq*4,hom+110);c.lineTo(2,hom+134);c.lineTo(-16,hom+108);c.closePath()},'#e2433f',7);caja(-an*.84,hip-8,an*1.68,22,6,'#3a2a22',6);
   if(p.roto>0){forma(()=>{c.moveTo(-60,-260);c.lineTo(-40,-240);c.lineTo(-58,-222);c.lineTo(-36,-205)},null,7);elip(52,-215,17,12,'rgba(70,45,30,.45)',0)}}
  if(p.q=='jefe'){for(const s of[-1,1])forma(()=>{c.moveTo(s*70,hom-4);c.lineTo(s*62,hip+6)},null,17);forma(()=>{c.moveTo(-14,hom-6);c.lineTo(14,hom-6);c.lineTo(22,hom+90);c.lineTo(0,hom+112);c.lineTo(-22,hom+90);c.closePath()},'#3d7a5a',7)}
  if(p.q=='jug'){forma(()=>{c.moveTo(-34,hom-4);c.quadraticCurveTo(-30,hom+60,-24,hom+70);c.moveTo(34,hom-4);c.quadraticCurveTo(30,hom+60,24,hom+70)},null,7)}
  con(()=>{c.translate(0,hom-6);c.rotate(p.cab);cabeza(p,k)});
  brazo(an*.72,p.bi)})}
function ojos(p,y,sep,r,t){const R=r*(1+.28*p.susto);for(const s of[-1,1]){elip(s*sep+8,y,R*.92,R,'#fff',7);const px=s*sep+8+cl(p.ojo[0],-1,1)*R*.42,py=y+cl(p.ojo[1],-1,1)*R*.42;c.beginPath();c.arc(px,py,R*(.42-.2*p.susto),0,7);c.fillStyle=INK;c.fill();c.beginPath();c.arc(px-R*.12,py-R*.15,R*.11,0,7);c.fillStyle='#fff';c.fill();
  if(p.parp>0)con(()=>{c.beginPath();c.ellipse(s*sep+8,y,R*.92+4,R+4,0,0,7);c.clip();c.fillStyle=t;c.fillRect(-300,y-R-6,600,(2*R+8)*p.parp);forma(()=>{c.moveTo(-300,y-R+(2*R+2)*p.parp);c.lineTo(300,y-R+(2*R+2)*p.parp)},null,7)})}}
function labios(x,y,a,b,f){ if(a<.06){forma(()=>{c.moveTo(x-b*.7,y+f*8);c.quadraticCurveTo(x,y-f*12,x+b*.7,y+f*8)},null,8);return}
 const h=12+a*46;con(()=>{forma(()=>c.ellipse(x,y+h*.35,b*(.62+.3*a),h*.72,0,0,7),'#6d1430',8);c.clip();c.fillStyle='#fff';c.fillRect(x-b,y-h*.5,b*2,h*.34);c.beginPath();c.ellipse(x,y+h*.95,b*.55,h*.42,0,0,7);c.fillStyle='#f0708a';c.fill()});}
function cabeza(p,k){
 if(p.q=='beto'){elip(-104,-118,24,30,k.piel);elip(104,-118,24,30,k.piel);
  forma(()=>{c.moveTo(-104,-150);c.bezierCurveTo(-112,-20,-70,14,0,14);c.bezierCurveTo(74,14,112,-20,106,-150);c.bezierCurveTo(98,-262,-98,-262,-104,-150)},k.piel);
  forma(()=>{c.moveTo(-108,-138);c.bezierCurveTo(-128,-262,-30,-292,40,-270);c.bezierCurveTo(98,-258,118,-210,108,-138);c.bezierCurveTo(96,-176,88,-196,66,-208);c.bezierCurveTo(20,-186,-40,-190,-72,-212);c.bezierCurveTo(-92,-190,-100,-170,-108,-138)},'#3b2417');
  forma(()=>{c.moveTo(4,-272);c.quadraticCurveTo(8,-322,48,-318);c.moveTo(-14,-270);c.quadraticCurveTo(-24,-314,6,-330)},null,8);
  c.fillStyle='rgba(235,95,80,.28)';for(const s of[-68,76]){c.beginPath();c.ellipse(s,-66,22,14,0,0,7);c.fill()}
  ojos(p,-122,43,40,'#c4855a');for(const s of[-1,1])forma(()=>{c.moveTo(8+s*22,-184-p.susto*24+p.ceja*14);c.lineTo(8+s*76,-184-p.susto*24-p.ceja*14)},null,14);
  labios(10,-32,p.boca,44,p.fel||0);
  forma(()=>{c.moveTo(8,-70);c.bezierCurveTo(44,-74,66,-54,72,-38);c.bezierCurveTo(46,-42,28,-44,8,-48);c.bezierCurveTo(-12,-44,-32,-42,-56,-38);c.bezierCurveTo(-50,-54,-28,-74,8,-70)},'#3b2417',6);
  elip(12,-86,20,16,'#cb8456',7);
  if(p.roto>0){con(()=>{c.translate(66,-216);c.rotate(.5);caja(-32,-11,64,22,9,'#f7d9b0',6)});if(p.roto>1){con(()=>{c.translate(-72,-60);c.rotate(-.4);caja(-28,-10,56,20,8,'#f7d9b0',6)})}}
 }else if(p.q=='jefe'){elip(-122,-110,24,32,k.piel);elip(122,-110,24,32,k.piel);
  forma(()=>{c.moveTo(-122,-130);c.bezierCurveTo(-150,10,-70,30,0,30);c.bezierCurveTo(70,30,150,10,122,-130);c.bezierCurveTo(112,-262,-112,-262,-122,-130)},p.enojo?'#ee8f70':k.piel);
  for(const s of[-1,1])forma(()=>{c.moveTo(s*122,-140);c.quadraticCurveTo(s*146,-190,s*108,-206);c.quadraticCurveTo(s*98,-170,s*122,-140)},'#b9b3b0');
  c.beginPath();c.ellipse(-34,-212,26,10,-.4,0,7);c.fillStyle='rgba(255,255,255,.5)';c.fill();
  ojos(p,-122,42,36,'#d08c66');for(const s of[-1,1])forma(()=>{c.moveTo(8+s*14,-172-p.susto*26+p.ceja*16);c.lineTo(8+s*80,-172-p.susto*26-p.ceja*16)},null,20);
  labios(8,-26,p.boca,58,p.fel||0);forma(()=>{c.moveTo(8,-74);c.bezierCurveTo(70,-78,96,-46,92,-30);c.bezierCurveTo(50,-40,-34,-40,-76,-30);c.bezierCurveTo(-80,-46,-54,-78,8,-74)},'#b9b3b0',7);elip(10,-84,27,21,'#dc946c',7)
 }else{ // el jugador: pasamontañas, sin expresión
  forma(()=>{c.moveTo(-100,-140);c.bezierCurveTo(-108,-10,-66,14,0,14);c.bezierCurveTo(66,14,108,-10,100,-140);c.bezierCurveTo(94,-256,-94,-256,-100,-140)},'#2b2b35');
  forma(()=>c.roundRect(-74,-162,164,78,39),'#e0a87c',8);ojos(Object.assign({},p,{parp:Math.max(p.parp,.3)}),-122,40,30,'#c08a60');
  c.strokeStyle='#454552';c.lineWidth=5;for(let i=0;i<3;i++){c.beginPath();c.moveTo(-66,-52+i*18);c.quadraticCurveTo(0,-38+i*18,66,-52+i*18);c.stroke()}
  con(()=>{c.scale(p.dir,1);c.textAlign='center';c.font='34px Pop';caja(-104,-352,208,56,16,'#39e07a',7);c.fillStyle=INK;c.fillText('JUGADOR',0,-312);forma(()=>{c.moveTo(-18,-294);c.lineTo(18,-294);c.lineTo(0,-270);c.closePath()},'#39e07a',7)})}}
function llanta(x,y,r,g){con(()=>{c.translate(x,y);c.rotate(g);elip(0,0,r,r,'#2a2333');elip(0,0,r*.55,r*.55,'#e9e4ee',7);for(let i=0;i<5;i++){c.rotate(Math.PI*2/5);forma(()=>{c.moveTo(0,0);c.lineTo(0,-r*.45)},null,7)}})}
function carro(x,y,s,g,o={}){con(()=>{c.translate(x,y);c.scale(s,s);c.rotate(o.rot||0);
 forma(()=>{c.moveTo(-150,-205);c.lineTo(-95,-318);c.quadraticCurveTo(-88,-332,-66,-332);c.lineTo(96,-332);c.quadraticCurveTo(118,-332,130,-314);c.lineTo(196,-205);c.closePath()},(o.col||'#ff5b7f'));
 forma(()=>{c.moveTo(-118,-208);c.lineTo(-76,-298);c.lineTo(4,-298);c.lineTo(4,-208);c.closePath()},'#bfeaf7',7);forma(()=>{c.moveTo(24,-208);c.lineTo(24,-298);c.lineTo(94,-298);c.lineTo(152,-208);c.closePath()},'#bfeaf7',7);
 if(o.jug)con(()=>{c.beginPath();c.rect(24,-300,130,92);c.clip();elip(84,-222,46,56,'#2b2b35',7);caja(62,-244,62,26,13,'#e0a87c',6);c.fillStyle=INK;c.fillRect(90,-238,9,13);c.fillRect(108,-238,9,13)});
 forma(()=>{c.moveTo(-340,-92);c.quadraticCurveTo(-350,-196,-300,-204);c.lineTo(210,-210);c.quadraticCurveTo(332,-196,350,-140);c.quadraticCurveTo(356,-92,340,-60);c.lineTo(-330,-60);c.closePath()},(o.col||'#ff5b7f'));
 c.fillStyle='rgba(255,255,255,.35)';c.beginPath();c.roundRect(-300,-186,470,16,8);c.fill();forma(()=>{c.moveTo(14,-204);c.lineTo(14,-74);},null,6);caja(-40,-160,40,14,7,'#fff',5);
 elip(322,-146,22,26,'#fff3a8',7);caja(-350,-160,26,42,8,'#ff3344',7);caja(-356,-84,712,26,12,'#d9d5e2',7);
 if(o.mono){for(const d of[-1,1])forma(()=>{c.moveTo(16,-346);c.bezierCurveTo(16+d*30,-420,16+d*120,-410,16+d*96,-350);c.bezierCurveTo(16+d*86,-318,16+d*30,-326,16,-346)},'#ffd23e',8);elip(16,-348,20,20,'#ffb800',8)}
 llanta(-210,-56,60,g);llanta(218,-56,60,g)})}
function bici(x,y,s,g,rot=0){con(()=>{c.translate(x,y);c.rotate(rot);c.scale(s,s);for(const X of[-150,150]){elip(X,-86,86,86,null,20);c.lineWidth=7;c.strokeStyle='#cfcad8';c.beginPath();c.arc(X,-86,86,0,7);c.stroke();con(()=>{c.translate(X,-86);c.rotate(g);c.lineWidth=4;c.strokeStyle='#8b8496';for(let i=0;i<4;i++){c.rotate(Math.PI/4);c.beginPath();c.moveTo(-76,0);c.lineTo(76,0);c.stroke()}})}
 const tubo=(...p)=>{for(const[w,q]of[[26,INK],[12,'#35c9a5']]){c.lineWidth=w;c.strokeStyle=q;c.lineJoin='round';c.lineCap='round';c.beginPath();c.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1]);c.stroke()}};tubo(-150,-86,-60,-230,100,-240,0,-86,-150,-86);tubo(0,-86,-66,-258);tubo(150,-86,96,-290,140,-306);caja(-116,-282,96,26,13,'#33222c',7);elip(0,-86,20,20,'#ddd',7)})}
function patineta(x,y,s,rot=0,g=0){con(()=>{c.translate(x,y);c.rotate(rot);c.scale(s,s);for(const X of[-92,92])elip(X,-20,22,22,'#fff1b0',8);forma(()=>{c.moveTo(-190,-74);c.quadraticCurveTo(-160,-46,-130,-46);c.lineTo(130,-46);c.quadraticCurveTo(160,-46,190,-74)},null,34);c.lineWidth=17;c.strokeStyle='#ff9b3d';c.beginPath();c.moveTo(-190,-74);c.quadraticCurveTo(-160,-46,-130,-46);c.lineTo(130,-46);c.quadraticCurveTo(160,-46,190,-74);c.stroke()})}
function palma(x,y,s,t){con(()=>{c.translate(x,y);c.scale(s,s);forma(()=>{c.moveTo(-20,0);c.quadraticCurveTo(-6,-300,34,-560);c.lineTo(58,-556);c.quadraticCurveTo(28,-300,26,0);c.closePath()},'#a8694d',8);c.translate(46,-560);for(const a of[-2.7,-2.1,-1.2,-.5,.1,3.3]){con(()=>{c.rotate(a+Math.sin(t*1.5+a)*.04);forma(()=>{c.moveTo(0,0);c.quadraticCurveTo(110,-66,230,34);c.quadraticCurveTo(110,6,0,0)},'#2f9e6b',8)})}})}
function ciudad(sc,t,cielo=['#4b2a86','#ff6f91','#ffc46b']){const g=c.createLinearGradient(0,0,0,1200);cielo.forEach((q,i)=>g.addColorStop(i/2,q));c.fillStyle=g;c.fillRect(0,0,W,H);
 c.fillStyle='rgba(255,240,180,.25)';c.beginPath();c.arc(760,760,250,0,7);c.fill();c.fillStyle='#fff0a8';c.beginPath();c.arc(760,760,185,0,7);c.fill();
 c.fillStyle='rgba(255,255,255,.35)';for(let i=0;i<5;i++){const x=((i*330-sc*.05)%1500+1500)%1500-200,y=420+azar(i)*260;c.beginPath();c.roundRect(x,y,220,34,17);c.roundRect(x+50,y-24,110,40,20);c.fill()}
 for(const[v,q,l,hb,w]of[[.12,'#a04c94','#c86fa5',420,170],[.28,'#5f3580','#ffd98a',330,210]])for(let i=-1;i<9;i++){const n=i+Math.floor(sc*v/w),x=i*w-(sc*v)%w,h=hb*(.55+azar(n*3+w)*.75);c.fillStyle=q;c.fillRect(x,1140-h,w-14,h);c.fillStyle=l;for(let a=0;a<4;a++)for(let b=0;b<h/52-1;b++)if(azar(n*31+a*7+b*3+w)>.45)c.fillRect(x+20+a*(w-50)/4,1140-h+22+b*52,20,26)}
 for(let i=-1;i<4;i++){const w=560;palma(i*w-(sc*.6)%w+170,1190,.95+azar(i+Math.floor(sc*.6/w))*.25,t)}
 c.fillStyle='#e8a883';c.fillRect(0,1180,W,150);c.fillStyle='#c98468';for(let i=-1;i<7;i++)c.fillRect(i*200-sc%200,1180,7,150);c.fillStyle='#f6cfae';c.fillRect(0,1174,W,16);c.fillStyle='#7d4c5c';c.fillRect(0,1322,W,26);
 c.fillStyle='#4a3b57';c.fillRect(0,1348,W,H);c.fillStyle='#ffd86b';for(let i=-1;i<6;i++)c.fillRect(i*330-(sc*1.5)%330,1640,190,20)}
const sombra=(x,y,w,a=.28)=>{c.fillStyle=`rgba(25,10,35,${a})`;c.beginPath();c.ellipse(x,y,w,w*.13,0,0,7);c.fill()};
function polvo(x,y,k,s=1){if(k<=0||k>=1)return;for(let i=0;i<9;i++){const a=i*.7,d=sal(k)*(120+azar(i)*150)*s;c.globalAlpha=1-k;elip(x+Math.cos(a)*d,y-Math.abs(Math.sin(a))*d*.6,(48-i*2)*s*(1-k*.4),(44-i*2)*s*(1-k*.4),'#f8ead9',6)}c.globalAlpha=1}
function golpe(x,y,k,s=1){if(k<=0||k>=1)return;con(()=>{c.translate(x,y);c.rotate(.2);const z=s*(.6+sal(k)*.6);c.scale(z,z);for(const[r,q]of[[210,'#ffd23e'],[130,'#fff']])forma(()=>{for(let i=0;i<20;i++){const R=i%2?r*.52:r*(.85+azar(i)*.3);c.lineTo(Math.cos(i*Math.PI/10)*R,Math.sin(i*Math.PI/10)*R)}c.closePath()},q,10)})}
function rayas(t,n=16){c.strokeStyle='rgba(255,255,255,.5)';c.lineCap='round';for(let i=0;i<n;i++){const y=560+azar(i)*760,l=120+azar(i+9)*260,x=W+300-((t*2600+azar(i+3)*1700)%1900);c.lineWidth=4+azar(i)*6;c.beginPath();c.moveTo(x,y);c.lineTo(x+l,y);c.stroke()}}
function texto(s,x,y,tam,col,lw=.2){c.font=tam+'px Pop';c.textAlign='center';c.lineJoin='round';c.lineWidth=tam*lw;c.strokeStyle=INK;c.strokeText(s,x,y);c.fillStyle=col;c.fillText(s,x,y)}
function menos(s,k,y=640){if(k<=0||k>=1)return;con(()=>{const z=k<.18?mix(1.22,1,sal(k/.18)):1;c.translate(W/2,y-ent(pr(k,.8,1))*140);c.rotate(-.06);c.scale(z,z);c.globalAlpha=1-pr(k,.85,1);texto(s,0,0,132,'#ff4d5e',.24)})}
function tiembla(t,a,b,f){const k=pr(t,a,b);if(k>0&&k<1){const m=(1-k)*f;c.translate(Math.sin(t*113)*m,Math.cos(t*97)*m);c.translate(W/2,H/2);c.scale(1+m*.0022,1+m*.0022);c.translate(-W/2,-H/2)}}
function subtitulos(t){for(const s of SUBS)if(t>=s.a&&t<s.b){c.font='70px Pop';const pal=s.txt.split(' '),ls=[''];for(const w of pal){const u=ls.length-1;if(c.measureText(ls[u]+' '+w).width>900&&ls[u])ls.push(w);else ls[u]=(ls[u]+' '+w).trim()}const z=mix(.85,1,sal(pr(t,s.a,s.a+.1)));con(()=>{c.translate(W/2,400);c.scale(z,z);ls.forEach((l,i)=>texto(l,0,i*86,70,s.color,.22))})}}
