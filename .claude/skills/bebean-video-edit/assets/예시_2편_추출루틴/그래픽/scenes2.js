const at2=(x,y,s,f)=>{g.save();g.translate(x,y);g.scale(s,s);f();g.restore()};
const tint=(c,f)=>{const a=C.steel,b=C.steel2;C.steel=c;C.steel2=c;f();C.steel=a;C.steel2=b};
function head(x,y,w){rr(x-w*.22,y-112,w*.44,60,8);fs(C.steel2);rr(x-w/2,y-60,w,60,10);fs(C.steel)}
function rain(x,y,w,h,t,c=C.cold,n=7){for(let i=0;i<n;i++){const s=(t*2.2+rnd(i+11))%1;drop(x-w/2+w*(i+.5)/n,y+14+s*(h-14),8,c)}}
function clock(x,y,r,a){g.beginPath();g.arc(x,y,r,0,7);fs(C.white,6);for(let i=0;i<12;i++){const q=i*Math.PI/6;g.fillStyle=C.ink;g.beginPath();g.arc(x+r*.78*Math.cos(q),y+r*.78*Math.sin(q),2.5,0,7);g.fill()}g.beginPath();g.moveTo(x,y);g.lineTo(x+r*.62*Math.sin(a),y-r*.62*Math.cos(a));fs(null,6)}
function spin(x,y,rx,t,c=C.yel){g.save();g.translate(x,y);g.scale(1,.32);g.beginPath();g.arc(0,0,rx,.35,Math.PI-.35);g.lineWidth=22;g.strokeStyle=C.ink;g.stroke();g.lineWidth=12;g.strokeStyle=c;g.stroke();g.restore();const ex=x-rx*Math.cos(.35),ey=y+rx*.32*Math.sin(.35);poly([[ex-15,ey+6],[ex+17,ey+2],[ex-4,ey-24]],c,5)}
function tamperS(x,y,w,a,th){tamper(x,y,w,a);if(th==null)return;g.save();g.translate(x,y);g.rotate(a);for(let k=0;k<3;k++){const q=th+k*2.094;if(Math.cos(q)>0){g.fillStyle=k?'#7d848b':C.yel;g.fillRect(w/2*.94*Math.sin(q)-5*Math.cos(q),-42,10*Math.cos(q)+2,38)}}g.restore()}
function lump(x,y,r,i,k=0,dens=0){const n=26;for(let j=0;j<n;j++){const a=rnd(i*50+j)*6.283,q=Math.sqrt(rnd(i*70+j))*r;grain(x+q*Math.cos(a)*(1+k*2.4),y+q*Math.sin(a)*(1+k*1.1),6.5,i*100+j,k>.6?(j%2?C.cofL:C.cofD):(dens?'#220f05':C.cofD))}
 if(k<.5){g.save();g.globalAlpha*=1-k*2;g.beginPath();g.arc(x,y,r+6,0,7);g.setLineDash([]);g.lineWidth=5;g.strokeStyle=C.yel;g.stroke();g.restore()}}
// 레벨링 툴 단면(테두리 턱 + 아래 시옷 날)
function leveler(x,y,w,th){rr(x-w*.36,y-148,w*.72,50,10);fs(C.cream);rr(x-w/2-24,y-100,w+48,30,7);fs(C.steel2);rr(x-w/2,y-72,w,52,4);fs(C.steel);
 for(let k=0;k<3;k++){const q=th+k*2.094,c=Math.cos(q),X=x+w*.4*Math.sin(q);if(c>-.2)poly([[X-26,y-20],[X+26,y-20],[X+10,y],[X-10,y]],c>.3?C.steel:C.steel2,4)}}
// 레벨링 툴 밑면: 시옷 날
function under(x,y,r,th){g.beginPath();g.arc(x,y,r,0,7);fs(C.steel2);g.save();g.translate(x,y);g.rotate(th);for(let k=0;k<3;k++){g.save();g.rotate(k*2.094);poly([[-11,4],[-13,-r+9],[13,-r+9],[11,4]],C.cream,5);g.restore()}g.beginPath();g.arc(0,0,15,0,7);fs(C.cream,5);g.restore()}
const rough=(q)=>42*Math.sin(q*6.2+.6)+14*Math.sin(q*15);
const mound=(w)=>(q=>Math.exp(-Math.pow((q-.5)/w,2)));
const jag=(x,y0,y1,i,n=7)=>[...Array(n+1)].map((_,k)=>[x+(k%2?1:-1)*(8+12*rnd(i*9+k)),mix(y0,y1,k/n)]);
const part=(p,k)=>{const m=k*(p.length-1),n=Math.floor(m),r=p.slice(0,n+1);if(n<p.length-1)r.push([mix(p[n][0],p[n+1][0],m-n),mix(p[n][1],p[n+1][1],m-n)]);return r};
Object.assign(SC,{
cool:{a:75,b:100.8,f:t=>panel(t,75,100.8,t<81.8?'스팀완드 단면':'쿨터치 스팀완드 단면',()=>{
 const tube=O(t,81.8,83.6),on=P(t,77.2,77.8),W=S(t,93.2,96)*.5;
 g.save();g.translate(290,120);g.rotate(.1);rr(-90,0,180,90,14);fs(C.steel2);g.beginPath();g.arc(0,112,60,0,7);fs(C.steel);
 const w0=S(t,78,81.5)*(1-S(t,82.6,84.6));const wall=g.createLinearGradient(0,150,0,580);wall.addColorStop(0,col(C.steel,C.hot,w0));wall.addColorStop(.6,col(C.steel,C.hot,w0));wall.addColorStop(1,col(C.steel,C.warm,Math.max(w0,W*1.7)));
 rr(-72,150,144,430,10);fs(wall);poly([[-72,570],[72,570],[34,630],[-34,630]],wall);
 g.save();g.beginPath();g.rect(-60,150,120,150+330*1);g.clip();g.translate(0,-480*(1-tube));rr(-50,152,100,440,8);fs('#F6D98A',5);for(let i=0;i<26;i++){g.strokeStyle='rgba(20,20,20,.35)';g.lineWidth=3;g.beginPath();g.moveTo(-48,170+i*17);g.lineTo(-30,160+i*17);g.moveTo(30,170+i*17);g.lineTo(48,160+i*17);g.stroke()}g.restore();
 rr(-28,60,56,545,6);fs('#23272b',5);g.save();g.beginPath();g.rect(-26,62,52,541);g.clip();g.fillStyle=col('#23272b',C.hot,on);g.fillRect(-26,62,52,541);
 for(let i=0;i<44;i++){const s=((t-77.2)*(.9+.5*rnd(i))+rnd(i+50))%1;if(t>77.2)puff((rnd(i+9)-.5)*32,62+s*560,17+12*rnd(i),.8*on)}g.restore();
 if(t>77.8)for(let i=0;i<36;i++){const s=((t-77.8)*(1.1+.5*rnd(i))+rnd(i+70))%1,d=(i%2?1:-1)*(.15+.4*rnd(i+3));puff(d*180*s,632+s*140,14+48*s,.7*(1-s)*on)}g.restore();
 for(const[x,y,q]of[[95,360,0],[455,340,.4]])heat(x,y,110,t+q,w0);
 heat(100,640,90,t,S(t,94.6,95.6));heat(430,640,90,t+.5,S(t,94.6,95.6),C.warm);
 tag(552,150,'열 막는 튜브',{al:'r',sz:28,c:C.yel,k:O(t,82.4,82.7)});if(t>82.6)lead(452,196,340,300,O(t,82.6,82.9));
 tag(28,430,'덜 뜨거움',{sz:28,k:O(t,87.2,87.5)*(1-P(t,93.2,93.4))});tag(552,700,'많이 쓰면 여기는 뜨거움',{al:'r',sz:25,k:O(t,94.6,94.9)})})},
bask:{a:268.4,b:292.4,f:t=>panel(t,268.4,292.4,'바스켓',()=>{
 const bk=(x,yb,h,r,k,f,i)=>{if(k<=0)return;const s=5.35,w=60*s*.42,H=h*s*.95*.95,L=x-w/2,R=x+w/2;g.save();g.translate(0,-40*(1-k));g.globalAlpha*=k;const T=yb-H;
  g.beginPath();g.moveTo(L,T);g.lineTo(L,yb-r);g.quadraticCurveTo(L,yb,L+r,yb);g.lineTo(R-r,yb);g.quadraticCurveTo(R,yb,R,yb-r);g.lineTo(R,T);g.closePath();fs(C.steel);g.save();g.clip();
  g.fillStyle='rgba(255,255,255,.55)';g.fillRect(L+14,T,12,H);g.fillStyle='rgba(20,20,20,.14)';g.fillRect(R-22,T,22,H);
  if(f>0){g.fillStyle=C.cof;g.fillRect(L,yb-H*.8*f,w,H);for(let j=0;j<70;j++)grain(L+w*rnd(j+i*80+500),yb-H*.8*f*rnd(j*3+i*90+901),5,j,j%2?C.cofL:C.cofD)}
  for(let j=1;j<10;j++){g.fillStyle=C.ink;g.fillRect(L+w*j/10-2,yb-7,4,7)}g.restore();
  if(i<3){g.beginPath();g.moveTo(L-3,yb-H*.74);g.lineTo(R+3,yb-H*.74);fs(null,4)}
  rr(L-11,T-9,w+22,13,6);fs(C.steel,5);g.restore()};
 const xs=[106,290,474],f=S(t,284.6,288.6),ys=[340,650];
 [24.5,26.5,28.5].forEach((h,i)=>bk(xs[i],ys[0]+(t>280&&t<283?-8*Math.abs(Math.sin((t-280)*3.14+i)):0),h,24,O(t,269+i*.7,269.5+i*.7),f,i));
 [24.2,26,28].forEach((h,i)=>bk(xs[i],ys[1]+(t>280&&t<283?-8*Math.abs(Math.sin((t-280)*3.14+i)):0),h,9,O(t,275.9+i*.7,276.4+i*.7),f,i+3));
 for(const y of ys){g.save();g.globalAlpha*=y==340?1:O(t,275.6,275.9);g.beginPath();g.moveTo(30,y+4);g.lineTo(550,y+4);fs(null,6);g.restore()}
 tag(290,362,'IMS',{al:'c',sz:34,c:C.yel,k:O(t,269,269.3)});tag(290,672,'VST',{al:'c',sz:34,c:C.yel,k:O(t,275.9,276.2)})})},
hold:{a:320.4,b:343.2,f:t=>panel(t,320.4,343.2,'포터필터 보관',()=>{keep(t,S(t,322,323.4),325,S(t,328,333.5),330.2)})},
pour:{a:345,b:375.4,f:t=>panel(t,345,375.4,t<355.6?'커피가 추출되는 원리':'바스켓 온도 차이',()=>{
 if(t<355.6){const f=P(t,346.8,348.6),w=S(t,348.8,349.6),o=S(t,350.6,351.6);head(290,250,300);
  if(w>0)rain(290,250,220,120,t,C.hot);filter(290,380,250,150,(L,R,B)=>{bed(L,R,B,q=>112*f,{fly:i=>(1-f)*160*rnd(i+4)});if(w>0){g.save();g.globalAlpha*=w;g.fillStyle=C.hot;g.fillRect(L,B-140,250,26);g.restore()}
   if(o>0)for(let i=0;i<4;i++)flow([[L+45+i*54,B-112],[L+45+i*54,mix(B-112,B,o)]],7,C.hot,t+i)},{handle:false});
  if(o>0)flow([[290,628],[290,mix(628,700,o)]],14,'#7A4320',t);cup(290,682,58*P(t,351.4,355.4),C.cof)}
 else{const go=S(t,356.1,357);const one=(cx,cold,t0)=>{const k=S(t,t0,t0+2);at2(cx,0,.62,()=>{head(0,330,280);if(go>0)rain(0,330,200,125,t,C.hot);
   tint(cold?col(C.steel,C.cold,.62):col(C.steel,C.hot,.8),()=>filter(0,465,240,150,(L,R,B)=>{bed(L,R,B,q=>112,{n:200});if(go>0){g.fillStyle=C.hot;g.fillRect(L,B-138,240,24);for(let i=0;i<4;i++){const x=L+42+i*52,G=g.createLinearGradient(0,B-112,0,B);G.addColorStop(0,C.hot);G.addColorStop(1,cold?col(C.hot,'#8FB4E8',k):C.hot);flow([[x,B-112],[x,B]],9,G,t+i)}}},{handle:false}));
   if(go>0)flow([[0,712],[0,860]],18,cold?col(C.hot,'#8FB4E8',k):C.hot,t);poly([[-90,862],[90,862],[74,930],[-74,930]],C.steel2)});
  if(!cold)for(let i=0;i<2;i++)heat(cx+(i?112:-112),380,56,t+i,.9);
  thermo(cx,598,84,cold?mix(.9,.42,k):.9,cold?col(C.hot,'#8FB4E8',k):C.hot)};
  one(152,false,358);one(428,true,358);tag(152,104,'뜨거운 바스켓',{al:'c',sz:26});tag(428,104,'차가운 바스켓',{al:'c',sz:26});
  tag(152,742,'그대로 뜨거움',{al:'c',sz:23,k:O(t,365.4,365.7)});tag(428,742,'미지근해짐',{al:'c',sz:23,c:C.yel,k:O(t,361.5,361.8)})}})},
twocup:{a:375.8,b:399.9,f:t=>panel(t,375.8,399.9,t<382.6?'커피 두 잔':'포터필터 보관',()=>{
 if(t<382.6){for(const[cx,c,h,a]of[[160,'#4A2410',.92,376.2],[420,'#A9713A',.42,378]]){const k=O(t,a,a+.4);g.save();g.globalAlpha*=k;thermo(cx,170,170,h*P(t,a,a+.8),h>.5?C.hot:'#8FB4E8');cup(cx,520,70*P(t,a,a+.9),c);if(h>.5)for(let i=0;i<14;i++){const s=(t*.5+rnd(i))%1;puff(cx+(rnd(i+2)-.5)*110,505-s*90,14+16*s,.7*(1-s))}g.restore()}
  tag(160,650,'뜨거운 물',{al:'c',sz:26,k:O(t,376.2,376.5)});tag(420,650,'덜 뜨거운 물',{al:'c',sz:26,k:O(t,378,378.3)});tag(290,330,'≠',{al:'c',sz:48,c:C.yel,k:O(t,380.6,380.9)})}
 else keep(t,1-S(t,383.6,384.4)*(1-S(t,386.2,387))-S(t,390.6,391.4)*(1-S(t,394.8,395.8)),0,0,0,true)})},
mud:{a:436,b:460.9,f:t=>panel(t,436,460.9,'젖은 바스켓 단면',()=>{
 const X=225,Y=360,w=270,d=170,B=Y+d,f=P(t,438,440.6),m=S(t,441.4,444.4),dry=S(t,445.6,449.2),wt=S(t,450.2,451);
 if(wt>0){head(X,Y-90,300);rain(X,Y-90,210,95,t)}
 filter(X,Y,w,d,(L,R)=>{if(wt>0){g.fillStyle=C.cold;g.fillRect(L,B-150*wt,w,d)}
  if(f>0)bed(L,R,B-0,q=>118*f,{fly:i=>(1-f)*260*rnd(i+4),body:col(C.cof,'#3b2012',m*.4)});
  const n=26;for(let i=0;i<n;i++){const x=L+12+(w-24)*rnd(i+30),y=i<18?B-12:B-20-120*rnd(i+60);const q=i<18?x:(i%2?L+9:R-9);if(m<1){g.save();g.globalAlpha*=1-m;drop(q,y,9,'#7FB2FF');g.restore()}}
  if(m>0){const hh=34*m;g.beginPath();g.moveTo(L-9,B+9);g.lineTo(L-9,B-hh);for(let i=0;i<=16;i++)g.lineTo(L+w*i/16,B-hh+4*Math.sin(i*2.1));g.lineTo(R+9,B+9);g.closePath();fs(col('#6B3F22','#1E0F07',dry),5);
   if(dry>.5)for(let i=0;i<6;i++){g.save();g.globalAlpha*=(dry-.5)*2;g.beginPath();g.moveTo(L+30+i*42,B-hh+4);g.lineTo(L+38+i*42,B-18);g.lineTo(L+28+i*42,B-6);g.lineWidth=4;g.strokeStyle='#8a5a36';g.stroke();g.restore()}}
  if(wt>0)for(let i=0;i<5;i++){const k=S(t,451,453);flow([[L+30+i*52,B-118],[L+30+i*52,mix(B-118,B-46,k)]],8,C.cold,t<453?t:453)}});
 for(let i=0;i<3;i++)heat(X-90+i*90,B+190,64,t+i*.4,S(t,445.2,446)*(1-S(t,449.6,450.2)));
 if(t>452.8){const s=((t-452.8)*.55)%1;drop(X,B+104+s*90,9,'#7A4320');cup(X,B+160,8,C.cof)}
 if(t>454.8){for(let i=0;i<3;i++){const x=X-80+i*80,y=B-52;g.beginPath();g.moveTo(x-13,y-13);g.lineTo(x+13,y+13);g.moveTo(x+13,y-13);g.lineTo(x-13,y+13);g.lineWidth=17;g.strokeStyle=C.ink;g.stroke();g.lineWidth=9;g.strokeStyle=C.yel;g.stroke()}}
 tag(552,130,'물기',{al:'r',sz:30,k:O(t,436.6,436.9)*(1-P(t,441.2,441.4))});tag(552,130,'진흙층',{al:'r',sz:30,c:C.yel,k:O(t,443.1,443.4)*(1-P(t,447.8,448))});tag(552,130,'딱딱하게 굳음',{al:'r',sz:30,c:C.yel,k:O(t,448.2,448.5)*(1-P(t,450,450.2))});tag(552,130,'막힘',{al:'r',sz:34,c:C.yel,k:O(t,452.8,453.1)});
 if(t>457.5){g.save();g.globalAlpha*=O(t,457.5,457.9);clock(486,690,58,(t-457.5)*3.2);g.restore()}})},
level:{a:642.6,b:672.6,f:t=>panel(t,642.6,672.6,'레벨링 툴 단면',()=>{levelScene(t,642.6,647,654.9,670)})},
check:{a:771.2,b:796,f:t=>panel(t,771.2,796,'템퍼 수평 확인',()=>{
 const X=225,Y=400,w=270,d=170,B=Y+d;const tl=.13*S(t,784.4,785.4);const w1=S(t,776.4,777)*(1-S(t,781.8,782.4)),w2=S(t,787.6,788.2);
 const th=t<784?(t-776.4)*3.4*(t>776.4?1:0):(t-787.6)*2.6*(t>787.6?1:0);const ph=t<784?0:Math.cos(th),a=tl*(ph||0);const h=q=>104-(t<784?0:Math.tan(a)*w*(q-.5));
 filter(X,Y,w,d,(L,R)=>bed(L,R,B,h));tamperS(X,B-104,w-8,a,th);
 if((w1>0&&t<784)||w2>0)spin(X,Y-150,150,t);
 g.save();g.globalAlpha*=O(t,772.6,773);g.setLineDash([16,12]);g.beginPath();g.moveTo(40,Y-22);g.lineTo(424,Y-22);g.lineWidth=6;g.strokeStyle=C.cream;g.stroke();g.restore();
 tag(552,130,'수평',{al:'r',sz:32,c:C.yel,k:O(t,779,779.3)*(1-P(t,783.6,783.8))});tag(552,130,'틈',{al:'r',sz:34,c:C.yel,k:O(t,785.6,785.9)});
 if(t>785.6&&t<787.6)lead(516,190,X+w/2-8,Y+2);
 if(t>791.7){const s=a>0?-1:1;arrow(X+s*180,Y-30,X+s*180,Y-104);if(t>793.4)arrow(X-s*180,Y-104,X-s*180,Y-30)}})},
fix:{a:797.3,b:814,f:t=>panel(t,797.3,814,'템퍼 수평 맞추기',()=>{
 const X=225,Y=400,w=270,d=170,B=Y+d;const first=t<803.7;const a=first?-.14*(1-S(t,800,801.6)):-.09*S(t,808.2,808.9)*(1-S(t,810.6,811.6));
 const up=first?0:(1-S(t,804.3,805.3))*70*S(t,803.7,804.1);const th=t>806?(Math.min(t,808.2)-806)*3.2:0;
 filter(X,Y,w,d,(L,R)=>bed(L,R,B,q=>104-Math.tan(a)*w*(q-.5)));tamperS(X,B-104-up,w-8,a,th);
 if(t>806&&t<808.1)spin(X,Y-150,150,t);
 const pr=first?(t>799.3&&t<801.8):(t>810&&t<811.8);if(pr){const s=1,q=6*Math.sin(t*14);arrow(X+s*120,Y-170+q,X+s*104,Y-62+q)}
 g.save();g.setLineDash([16,12]);g.beginPath();g.moveTo(40,Y-22);g.lineTo(424,Y-22);g.lineWidth=6;g.strokeStyle=C.cream;g.stroke();g.restore();
 const ok=first?O(t,801.8,802.1)*(1-P(t,803.5,803.7)):O(t,811.8,812.1);tag(552,130,'수평',{al:'r',sz:34,c:C.yel,k:ok});tag(552,130,'기울어짐',{al:'r',sz:30,k:first?1-P(t,801.4,801.7):O(t,808.7,809)*(1-P(t,811.4,811.7))})})},
dose:{a:862.4,b:875.7,f:t=>panel(t,862.4,875.7,'도징컵에 원두 받기',()=>{
 const k=P(t,863,874.6);const one=(X,rot)=>{const Y=330,w=190,H=330,B=Y+H,L=X-w/2,R=X+w/2,th=(t-863.4)*4.2;
  poly([[X-70,110],[X+40,110],[X+22,172],[X-52,172]],C.dark);rr(X-48,170,64,46,6);fs(C.steel2);
  g.save();g.globalAlpha*=.6;g.fillStyle='#E1E8EE';g.fillRect(L,Y,w,H);g.restore();
  bed(L+5,R-5,B-5,q=>rot?8+150*k+5*Math.sin(q*9+th):8+k*(330*Math.exp(-Math.pow((q-.22)/.27,2))+18),{n:260,tone:i=>rnd(i*3)<.5?C.cofL:C.cofD});
  for(let i=0;i<26;i++){const s=(t*1.6+rnd(i))%1,tx=rot?X+(rnd(i+7)-.5)*150*s:X-16-40*s+(rnd(i+7)-.5)*40*s,top=rot?B-10-150*k:B-20-300*k;if(t>863)grain(mix(X-16,tx,1),216+s*(Math.max(60,top-216)),5.5,i,i%2?C.cofL:C.cofD)}
  g.beginPath();g.moveTo(L-4,Y);g.lineTo(L-4,B);g.lineTo(R+4,B);g.lineTo(R+4,Y);g.lineWidth=18;g.strokeStyle=C.ink;g.lineCap='round';g.lineJoin='round';g.stroke();g.lineWidth=8;g.strokeStyle=C.dark;g.stroke();
  if(rot){spin(X,B+34,92,t)}};
 one(155,false);one(425,true);tag(155,724,'가만히',{al:'c',sz:36});tag(425,724,'돌리면',{al:'c',sz:36,c:C.yel})})},
combo:{a:940.9,b:956.6,f:t=>panel(t,940.9,956.6,'포터필터 단면',()=>{
 const X=225,Y=420,w=270,d=170,B=Y+d,k=S(t,943.4,946.6),dn=S(t,942.2,943.2),up=S(t,946.9,947.6),td=S(t,948,949.7),pr=S(t,949.8,950.6),tu=S(t,955.6,956.3);
 const lv=122+(1-k)*45;filter(X,Y,w,d,(L,R)=>bed(L,R,B,q=>mix(122+rough(q)*.8*(1-k),100,pr)));
 if(up<1)leveler(X,B-lv-300*(1-dn)-420*up,w-6,(t-943.2)*4.4);if(td>0)tamperS(X,B-mix(122,100,pr)-330*(1-td)-60*tu,w-8,0,t>951.6?(Math.min(t,953.2)-951.6)*4:0);
 if(t>943.3&&t<946.7)spin(X,Y-140,160,t);if(t>951.6&&t<953.2)spin(X,Y-140,160,t);if(t>949.6&&t<951)for(const s of[-1,1])arrow(X+s*150,Y-190,X+s*150,Y-96);
 tag(552,130,'레벨링',{al:'r',sz:30,k:O(t,942.4,942.7)*(1-P(t,946.9,947.1))});tag(552,130,'탬핑',{al:'r',sz:30,k:O(t,947.3,947.6)*(1-P(t,953,953.2))});tag(552,130,'수평',{al:'r',sz:34,c:C.yel,k:O(t,953.3,953.6)})})},
sizes:{a:987,b:1011.2,f:t=>panel(t,987,1011.2,'포터필터에 바로 받기',()=>{
 const X=225,Y=400,w=270,d=170,B=Y+d,k=P(t,993,1001.2),wt=S(t,1008.7,1009.4),run=P(t,1009.4,1010.5);
 const nm=1-P(t,1006,1006.6);
 if(wt<=0){poly([[X-90,112],[X+90,112],[X+56,190],[X-56,190]],C.dark);rr(X-46,188,92,40,6);fs(C.steel2);for(let i=0;i<60;i++){const s=(t*1.3+rnd(i))%1,l=i%2;if(t>989.7&&t<1001.2)grain(X+(l?1:-1)*(10+rnd(i+7)*100*s),228+s*(B-128*k-228),l?3.2:11,i,l?C.cofL:C.cofD)}}
 else{head(X,Y-90,300);rain(X,Y-90,210,95,t)}
 filter(X,Y,w,d,(L,R)=>{if(wt>0){g.fillStyle=C.cold;g.fillRect(L,B-152*wt,w,d)}
  bed(L,R,B,q=>4+116*k,{n:Math.round(760),uv:i=>{const u=rnd(i);return i%14==0?[u*.5,rnd(i+999)]:[.5+u*.5,rnd(i+999)]},size:i=>i%14==0?13:4,tone:i=>i%14==0?(i%28?'#7a4826':C.cofD):(i%3?C.cofL:'#7a4826'),body:'#D8B48C'});
  if(run>0)flow(part([[L+60,B-122],[L+44,B-84],[L+72,B-48],[L+52,B+2]],run),20,C.cold,t);if(t>1005.4){g.beginPath();g.setLineDash([12,10]);g.moveTo(X,B-130);g.lineTo(X,B);g.lineWidth=5;g.strokeStyle=C.cream;g.stroke();g.setLineDash([])}});
 if(t>1010.3)flow([[X-24,B+92],[X-24,B+190]],14,'#B98242',t);
 tag(X-84,B+112,'굵은 입자',{al:'c',sz:24,k:O(t,997.5,997.8)*(1-P(t,1005.4,1005.6))});tag(X+84,B+112,'얇은 입자',{al:'c',sz:24,k:O(t,999.5,999.8)*(1-P(t,1005.4,1005.6))});
 tag(X-84,B+112,'헐거움',{al:'c',sz:24,k:O(t,1007.1,1007.4)*(1-P(t,1010,1010.2))});tag(X+84,B+112,'빽빽함',{al:'c',sz:24,c:C.yel,k:O(t,1005.7,1006)});
 tag(552,240,'채널링',{al:'r',sz:30,c:C.yel,k:O(t,1009.9,1010.2)})})},
clump:{a:1045.2,b:1067,f:t=>panel(t,1045.2,1067,'뭉쳐서 나오는 원두',()=>{
 const X=225,Y=400,w=270,d=170,B=Y+d,k=P(t,1046.4,1056.6),wt=S(t,1060,1061),run=P(t,1062.4,1064.4);
 if(wt<=0){poly([[X-90,112],[X+90,112],[X+56,190],[X-56,190]],C.dark);rr(X-46,188,92,40,6);fs(C.steel2);if(k<1&&t>1046.2){for(let i=0;i<20;i++){const s=(t*1.3+rnd(i))%1;grain(X+(rnd(i+7)-.5)*200*s,228+s*(B-120*k-228),5,i,i%2?C.cofL:C.cofD)}}}
 else{head(X,Y-90,300);rain(X,Y-90,210,95,t)}
 filter(X,Y,w,d,(L,R)=>{if(wt>0){g.fillStyle=C.cold;g.fillRect(L,B-152*wt,w,d)}bed(L,R,B,q=>4+118*k,{tone:i=>rnd(i*3)<.5?C.cofL:'#7a4826',body:'#7a4a2a'})});
 g.save();g.beginPath();g.rect(X-w/2+3,0,w-6,B-4);g.clip();LP.forEach((p,i)=>{const t0=1047.4+i*1.5,s=P(t,t0,t0+.75);if(t>t0)lump(mix(X,X+p[0],s),mix(240,B+p[1],s*s),p[2],i)});
 if(run>0)[[[-122,-120],[-126,-70],[-112,-20],[-118,4]],[[-14,-120],[-8,-84],[-24,-40],[-12,4]],[[112,-120],[122,-76],[108,-32],[118,4]]].forEach((q,i)=>flow(part(q.map(v=>[X+v[0],B+v[1]]),run),11,C.cold,t+i));g.restore();
 tag(552,130,'덩어리',{al:'r',sz:30,c:C.yel,k:O(t,1048.6,1048.9)*(1-P(t,1062.6,1062.8))});tag(552,130,'물이 못 지나감',{al:'r',sz:26,c:C.yel,k:O(t,1062.9,1063.2)})})},
hard:{a:1068.2,b:1081.8,f:t=>panel(t,1068.2,1081.8,'뭉친 채로 탬핑하면',()=>{
 const X=225,Y=420,w=270,d=170,B=Y+d,dn=S(t,1073.6,1074.8),pr=S(t,1074.9,1076.1),h=mix(140,98,pr);
 filter(X,Y,w,d,(L,R)=>bed(L,R,B,q=>h+(1-pr)*10*Math.sin(q*11),{tone:i=>rnd(i*3)<.5?C.cofL:'#7a4826',body:'#7a4a2a'}));LP.forEach((p,i)=>{g.save();g.translate(X+p[0],B+p[1]*h/140*.92-2);g.scale(1+.1*pr,1-.18*pr);lump(0,0,p[2],i,0,pr>.5);g.restore()});
 tamper(X,B-h-190*(1-dn)-10*(1-pr),w-8,0);if(t>1074.6&&t<1076.4)for(const s of[-1,1])arrow(X+s*150,Y-190,X+s*150,Y-96);
 tag(552,130,'응어리',{al:'r',sz:32,c:C.yel,k:O(t,1070.9,1071.2)*(1-P(t,1077.2,1077.4))});tag(552,130,'여기만 빽빽함',{al:'r',sz:28,c:C.yel,k:O(t,1077.5,1077.8)});
 if(t>1077.5){const k=.5+.5*Math.sin((t-1077.5)*5);LP.forEach(p=>{g.save();g.globalAlpha*=k*.45;g.translate(X+p[0],B+p[1]*h/140*.92-2);g.scale(1.1,.82);g.beginPath();g.arc(0,0,p[2]+6,0,7);g.fillStyle=C.yel;g.fill();g.restore()})}})},
needle:{a:1094.9,b:1116.8,f:t=>panel(t,1094.9,1116.8,'침칠봉과 포터필터 단면',()=>{
 const X=225,Y=440,w=270,d=170,B=Y+d;const A=t<1105.6;const dn=A?S(t,1097,1098.6):S(t,1112.9,1113.8),k=A?S(t,1099.7,1103.8):S(t,1113.6,1116.4),sp=A?Math.max(0,t-1099.5):Math.max(0,t-1113.6),th=sp*5.2;const ring=A?0:O(t,1109.7,1110.7);
 filter(X,Y,w,d,(L,R)=>bed(L,R,B,q=>132+(1-k)*12*Math.sin(q*11),{uv:i=>[(rnd(i)+.05*k*Math.sin(th+i))%1<0?0:cl(rnd(i)+.05*k*(sp>0?1:0)*Math.sin(th+i)),rnd(i+999)],tone:i=>rnd(i*3)<.5?C.cofL:'#7a4826',body:'#7a4a2a'}));
 LP.forEach((p,i)=>{const q=S(k,.1+i*.14,.4+i*.14);if(q<1){g.save();g.beginPath();g.rect(X-w/2+4,Y-40,w-8,d+36);g.clip();g.globalAlpha*=1-S(q,.6,1);lump(X+p[0]+10*q*Math.sin(th),B+p[1],p[2],i,q);g.restore()}});
 const y=Y-300*(1-dn);g.save();
 for(let i=0;i<8;i++){const q=th+i*.785,r=(.3+.16*(i%4))*w*.52,x=X+r*Math.cos(q);g.beginPath();g.moveTo(x,y-40);g.lineTo(x+3*Math.sin(th*2),y+d-14);g.lineWidth=8;g.strokeStyle=C.ink;g.stroke();g.lineWidth=3.5;g.strokeStyle=C.white;g.stroke()}
 rr(X-w/2-14,y-66,w+28,30,8);fs(C.dark);rr(X-14,y-126,28,62,6);fs(C.steel2);const kx=70*Math.cos(th);rr(X+Math.min(0,kx)-10,y-138,Math.abs(kx)+20,18,8);fs(C.dark);rr(X+kx-15,y-192,30,56,12);fs(C.dark);g.restore();
 if(ring>0){g.save();g.translate(0,-150*(1-ring));for(const s of[-1,1]){rr(X+s*(w/2+7)-9,Y-64,18,66,5);fs(C.dark)}g.restore()}
 if(sp>0&&k<1)spin(X,Y-190+60,185,t);
 tag(552,130,'뭉친 원두',{al:'r',sz:28,k:(A?1:0)*(1-P(t,1100.6,1100.9))});tag(552,130,'고르게 풀림',{al:'r',sz:28,c:C.yel,k:A?O(t,1103.2,1103.5)*(1-P(t,1105.3,1105.6)):O(t,1115.7,1116)});tag(552,130,'도징링',{al:'r',sz:28,k:A?0:O(t,1110,1110.3)*(1-P(t,1113.2,1113.4))})})},
dual:{a:1206.2,b:1220,f:t=>panel(t,1206.2,1220,'듀얼 보일러',()=>{
 const fl=S(t,1215.9,1216.2)*(1-S(t,1218.2,1218.6));
 const tank=(x,y,w,h,c,bub,n)=>{rr(x-16,y-16,w+32,h+32,52);fs(C.steel);rr(x,y,w,h,40);fs(c);g.save();g.clip();for(let i=0;i<22;i++){const s=(t*(bub?.8:.12)+rnd(i+n))%1;g.beginPath();g.arc(x+w*rnd(i+4+n),y+h-s*h,bub?4+6*rnd(i):3,0,7);g.fillStyle='rgba(255,255,255,.55)';g.fill()}if(bub){g.fillStyle='#EAF4F8';g.fillRect(x-5,y-5,w+10,46);for(let i=0;i<6;i++)puff(x+w*rnd(i+3)+8*Math.sin(t+i),y+22,26,.7)}g.restore();rr(x,y,w,h,40);fs(null,5)};
 tank(52,166,200,130,C.hot,true,1);tank(52,400,280,130,C.warm,false,40);
 tag(276,204,'스팀 보일러',{sz:27});tag(66,344-4,'추출 보일러',{sz:27,c:C.yel});
 flow([[330,466],[470,466],[470,520]],34,C.warm,fl>0?t:0,fl>0);rr(400,516,140,56,12);fs(C.steel);rr(420,570,100,22,6);fs(C.steel2);
 if(fl>0)for(let i=0;i<4;i++)flow([[436+i*23,598],[436+i*23,598+106*fl]],9*fl+1,C.warm,t+i*.2);
 if(t>1212.4){for(let i=0;i<7;i++){const s=t<1215.9?0:P(t,1215.9+i*.12,1216.9+i*.12);if(s<1){const x=432+i*13,y=596+s*108;grain(x,y,6,i,C.cofD)}}}
 poly([[380,706],[560,706],[546,760],[394,760]],C.steel2);
 thermo(96,572,116,.55+.012*Math.sin(t*3),C.warm);g.fillStyle=C.ink;g.fillRect(122,634,26,6);tag(158,614,'온도가 일정함',{sz:25,c:C.yel,k:O(t,1207.5,1207.8)});
 tag(552,344-4,'2초만 흘리기',{al:'r',sz:25,k:O(t,1215.9,1216.2)})})},
crack:{a:1238.8,b:1281.7,f:t=>panel(t,1238.8,1281.7,t<1250.8?'커피 퍽 단면':'추출할 때',()=>{
 const X=225,Y=400,w=270,d=170,B=Y+d,H=112,hit=1242.9,imp=t>hit?Math.exp(-(t-hit)*4)*Math.sin((t-hit)*50):0,ap=S(t,1242.3,hit),cr=S(t,1245.4,1248.6),wt=S(t,1250.8,1251.4),run=P(t,1251.6,1253.4),ov=S(t,1260.6,1266),out=P(t,1254.4,1255.2),fi=P(t,1255.2,1279);
 const dy=wt>0?0:60*(1-ap);head(X,Y-(wt>0?90:26)+imp*7,300);if(wt>0)rain(X,Y-90,210,95,t);
 g.save();g.translate(imp*12,dy+imp*5);
 const p1=jag(X-52,B-H,B+3,3,5),p2=[[p1[2][0],p1[2][1]],[X-92,B-58],[X-88,B-34],[X-108,B-14]],p3=[[p1[3][0],p1[3][1]],[X-18,B-52],[X-4,B-26],[X+18,B-18]];
 filter(X,Y,w,d,(L,R)=>{if(wt>0){g.fillStyle=C.cold;g.fillRect(L,B-150*wt,w,d)}bed(L,R,B,q=>H,{tone:i=>{const q=Math.abs(rnd(i)*w-(83));if(ov>0&&q<34)return col(rnd(i*3)<.5?C.cofL:C.cofD,'#120702',ov);return rnd(i*3)<.5?C.cofL:'#7a4826'},body:'#7a4a2a'});
  if(cr>0&&wt<1){for(const p of[p1,p2,p3]){const q=part(p,p==p1?cr:S(cr,.4,1));g.beginPath();q.forEach((v,i)=>i?g.lineTo(...v):g.moveTo(...v));g.lineJoin='round';g.lineWidth=15;g.strokeStyle=C.ink;g.stroke();g.lineWidth=6;g.strokeStyle=C.cream;g.stroke()}}
  if(run>0){flow(part(p1,run),14,C.cold,t)}});g.restore();
 if(t>hit&&t<hit+.7){const k=1-P(t,hit,hit+.7);for(const s of[-1,1]){g.save();g.globalAlpha*=k;g.translate(X+s*196,Y-14);const q=[];for(let i=0;i<16;i++){const r=i%2?16:40;q.push([r*Math.cos(i*.3927),r*Math.sin(i*.3927)])}poly(q,C.yel,5);g.restore()}}
 if(t<hit&&t>1241.6)arrow(X+190,Y+40,X+190,Y-60);
 if(out>0){const pale=S(t,1262,1277);flow([[X-24,B+92],[X-24,mix(B+92,B+196-56*fi,out)]],13,col('#7A4320','#E2B06A',pale),t);cup(X,B+112,58*fi,col('#5A3218','#D9A860',pale))}
 tag(552,130,'크랙',{al:'r',sz:34,c:C.yel,k:O(t,1247.2,1247.5)*(1-P(t,1250.6,1250.8))});tag(552,130,'틈으로만 흐름',{al:'r',sz:27,c:C.yel,k:O(t,1251.6,1251.9)*(1-P(t,1259.2,1259.4))});tag(552,130,'채널링',{al:'r',sz:32,c:C.yel,k:O(t,1265.4,1265.7)});
 if(t>1259.4&&t<1265.2){tag(552,130,'나머지는 덜 추출',{al:'r',sz:25,k:O(t,1259.6,1259.9)})}
 tag(X+122,B+110,'쓴맛',{sz:26,k:O(t,1271.5,1271.8)});tag(X+122,B+160,'연한 맛',{sz:26,k:O(t,1275.2,1275.5)})})},
wait:{a:1287.4,b:1318,f:t=>panel(t,1287.4,1318,'장착한 다음',()=>{
 const one=(cx,late)=>{const s0=late?1306:1290.2,ht=late?S(t,1292,1304.5):0,run=S(t,s0,s0+.6)*(1-S(t,s0+8.5,s0+9)),fi=P(t,s0+.6,s0+8.8);at2(cx,0,.62,()=>{const Y=400,B=Y+150;tint('#E58A68',()=>head(0,Y-22,280));
   filter(0,Y,240,150,(L,R)=>{const m=c=>col(c,C.hot,ht*.75);if(run>0){g.fillStyle=C.warm;g.fillRect(L,Y+8,240,40)}bed(L,R,B,q=>112,{n:210,body:m(C.cof),tone:i=>m(rnd(i*3)<.5?C.cofL:C.cofD)});if(run>0)for(let i=0;i<4;i++)flow([[L+42+i*52,B-112],[L+42+i*52,B]],7,C.warm,t+i)},{handle:false});
   if(run>0)flow([[0,B+96],[0,B+230-60*fi]],16,late?'#2b1207':'#7A4320',t);cup(0,B+140+30,62*fi,late?'#2b1207':C.cof)});
  for(let i=0;i<3;i++){const s=(t*.8+i/3)%1;g.save();g.globalAlpha*=(late&&t<s0?1:.35)*(1-s);const x=cx-44+i*44;arrow(x,226+s*26,x,254+s*26,C.hot,9);g.restore()}
  if(late&&ht>.2){heat(cx-112,360,60,t,ht);heat(cx+112,360,60,t+.4,ht)}
  g.beginPath();g.arc(cx,640,27,0,7);const pr=t>s0-.2;fs(pr?C.yel:C.white,6);if(pr&&t<s0+.6){g.beginPath();g.arc(cx,640,27+40*P(t,s0-.2,s0+.6),0,7);g.lineWidth=5;g.strokeStyle=C.yel;g.stroke()}
  g.beginPath();g.arc(cx,640,10,0,7);fs(pr?C.ink:null,5)};
 one(152,false);one(428,true);tag(152,104,'바로 추출',{al:'c',sz:27});tag(428,104,'기다렸다 추출',{al:'c',sz:27});
 if(t>1291.9){g.save();g.globalAlpha*=O(t,1291.9,1292.3);clock(520,560,44,(Math.min(t,1306)-1291.9)*2.4);g.restore()}
 tag(428,694,'퍽이 과열됨',{al:'c',sz:26,c:C.yel,k:O(t,1301.6,1301.9)*(1-P(t,1314,1314.2))});tag(290,694,'커피 맛이 달라짐',{al:'c',sz:28,c:C.yel,k:O(t,1315.4,1315.7)})})},
vary:{a:1326.3,b:1337.9,f:t=>panel(t,1326.3,1337.9,'같은 버튼을 눌러도',()=>{
 const L=[[1328.3,30],[1330.9,35],[1332.7,29],[1334,32]];let i=-1;L.forEach((v,j)=>{if(t>=v[0])i=j});const p=i<0?0:i==0?0:L[i-1][1],v=i<0?0:mix(p,L[i][1],O(t,L[i][0],L[i][0]+.6));
 g.beginPath();g.arc(290,170,40,0,7);fs(C.yel);g.beginPath();g.arc(290,170,16,0,7);fs(C.ink,4);const run=t>1327&&t<1334.6;rr(210,262,160,50,10);fs(C.steel);if(run)for(const s of[-13,13])flow([[290+s,318],[290+s,470]],9,'#7A4320',t);
 at2(290,390,1.35,()=>cup(0,0,v*1.95,C.cof));rr(150,522,280,82,14);fs('#23272b');g.font='800 52px Pretendard';g.fillStyle='#8FE3FF';g.textAlign='center';g.textBaseline='middle';g.fillText(v.toFixed(0)+' g',290,565);
 L.forEach((q,j)=>tag(92+j*132,656,q[1]+'g',{al:'c',sz:j==i?38:32,c:j==i?C.yel:C.cream,k:O(t,q[0]+.3,q[0]+.6)}));tag(28,104,'예시',{sz:22})})},
scale:{a:1362,b:1380,f:t=>panel(t,1362,1380,'저울로 확인하기',()=>{
 const again=t>1375.6,r=again?P(t,1376,1379):P(t,1366.6,1371.6),v=(again?30:35)*r,tip=S(t,1373.6,1374.6)*(1-S(t,1375.2,1375.6)),run=r>0&&r<1,n=Math.round(100*r);
 at2(150,210,.62,()=>{g.beginPath();g.arc(0,0,132,0,7);fs(C.steel);g.beginPath();g.arc(0,0,108,0,7);fs('#9CC3FF',5);g.save();g.rotate(r*52);for(let i=0;i<6;i++){g.rotate(Math.PI/3);g.beginPath();g.moveTo(-9,-14);g.bezierCurveTo(-30,-50,-24,-82,4,-97);g.bezierCurveTo(22,-82,16,-46,11,-14);g.closePath();fs(i?C.cream:C.yel,5)}g.beginPath();g.arc(0,0,21,0,7);fs(C.steel2,5);g.restore()});
 tag(400,180,n+'바퀴',{al:'c',sz:42,c:n>=100?C.yel:C.cream});rr(210,342,160,46,10);fs(C.steel);if(run)for(const s of[-12,12])flow([[290+s,394],[290+s,520]],8,'#7A4320',t);
 const sy=S(t,1364.6,1366);g.save();g.translate(290-200*tip,540-60*tip);g.rotate(-1.75*tip);cup(0,0-0,(again?v:35*r)*2*(1-S(tip,.4,1)),C.cof);g.restore();if(tip>.5)flow([[98,566],[98,830]],12*tip,C.cof,t);
 g.save();g.translate(0,120*(1-sy));g.globalAlpha*=sy;rr(160,640,260,70,12);fs('#23272b');g.font='800 44px Pretendard';g.fillStyle='#8FE3FF';g.textAlign='center';g.textBaseline='middle';g.fillText((tip>.3?0:v).toFixed(0)+' g',290,677);g.restore();
 tag(552,440,'35g → 버리기',{al:'r',sz:27,c:C.yel,k:O(t,1372.1,1372.4)*(1-P(t,1375.4,1375.6))});tag(552,440,'다시 추출',{al:'r',sz:27,k:O(t,1375.8,1376.1)});tag(28,104,'예시',{sz:22})})}
});
const LP=[[-82,-36,25],[42,-78,27],[84,-30,22],[-40,-92,20],[6,-28,18]];
// 장착(위) / 내려놓기(아래). m=1 장착, 0 내려놓음
function keep(t,m,t1,cold,tc,swap){const Tm=swap?mix(.25,1,m):1,X=170;
 const draw=(Y,k)=>at2(X,Y,.8,()=>tint(k>.5?col(C.steel,C.hot,(k-.5)*1.5):col(C.steel,C.cold,(.5-k)*1.3),()=>filter(0,0,230,95,null)));
 head(X,250,250);g.beginPath();g.moveTo(24,720);g.lineTo(556,720);fs(null,10);
 const hs=(a)=>{for(const x of[26,320])heat(x,430,70,t,a)};
 if(swap){draw(mix(564,276,m),Tm);if(m>.95)hs(.9);tag(552,130,m>.5?'뜨거움':'차가워짐',{al:'r',sz:32,c:m>.5?C.yel:C.cream});thermo(506,470,150,mix(.2,.92,Tm),m>.5?C.hot:C.cold)}
 else{draw(mix(330,276,m),mix(.5,1,S(t,323.4,325)));hs(Math.max(S(t,323.6,324.6)*.8,S(t,332.7,333.6)));
  const b=O(t,325.2,326.2);if(b>0){g.save();g.globalAlpha*=b;draw(564+40*(b-1),mix(.9,.08,cold));thermo(516,520,100,mix(.92,.2,cold),col(C.hot,C.cold,cold));g.restore()}
  tag(552,130,'뜨거움',{al:'r',sz:30,c:C.yel,k:O(t,335.8,336.1)});tag(552,736,'차가워짐',{al:'r',sz:30,k:O(t,330.4,330.7)});thermo(516,230,110,.92,C.hot)}}
function levelScene(t,a,s,e,z){const X=225,Y=440,w=270,d=170,B=Y+d;const n=t<s?0:t<e?(t-s)/(e-s)*4:mix(4,15,P(t,e+.4,z)),k=S(n,0,3.6),dn=S(t,s-1.2,s-.1);const lv=122+(1-k)*45;
 filter(X,Y,w,d,(L,R)=>bed(L,R,B,q=>122+rough(q+n*.11)*(1-k)*.95));leveler(X,B-lv-130*(1-dn),w-6,n*6.283);
 under(462,226,74,n*6.283+(t-a)*(t<s?.9:0));if(t<s)tag(462,318,'밑면',{al:'c',sz:22});
 const c=Math.floor(n+.02);if(t>s)tag(462,318,c+'번',{al:'c',sz:36,c:c==3||c==4?C.yel:C.cream});
 if(t>s&&t<z)spin(X,Y-158,160,t);
 if(t>657.2){g.save();g.setLineDash([14,10]);g.beginPath();g.moveTo(36,B-122);g.lineTo(424,B-122);g.lineWidth=6;g.strokeStyle=C.yel;g.stroke();g.restore();tag(552,738,'4번 뒤로는 높이 그대로',{al:'r',sz:28,c:C.yel,k:O(t,657.2,657.5)})}
 if(t>659.6&&t<666){for(const q of[-1,1])arrow(X+q*158,Y-130+6*Math.sin(t*6),X+q*158,Y-34+6*Math.sin(t*6))}}
