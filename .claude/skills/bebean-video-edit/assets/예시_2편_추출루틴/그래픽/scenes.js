const SC={
steam:{a:48.1,b:57.8,f:t=>panel(t,48.1,57.8,'스팀완드 단면',()=>{
 const H=S(t,49.6,54.2),on=P(t,49,49.6);
 
 g.save();g.translate(290,120);g.rotate(.13);
 {const q=10+5*Math.sin(t*7);g.save();g.globalAlpha*=H*.95;rr(-68-q,136-q,136+2*q,500+2*q,46);g.fillStyle=C.warm;g.fill();g.restore()}
 rr(-90,0,180,90,14);fs(C.steel2);g.beginPath();g.arc(0,112,54,0,7);fs(C.steel);
 // 관 벽
 const wall=g.createLinearGradient(0,150,0,590);wall.addColorStop(0,col(C.steel,C.hot,H*1.25));wall.addColorStop(1,col(C.steel,C.hot,H));
 rr(-54,150,108,430,10);fs(wall);poly([[-54,570],[54,570],[30,628],[-30,628]],wall);
 rr(-29,60,58,545,6);fs('#23272b',5);
 // 안쪽 수증기
 g.save();g.beginPath();g.rect(-27,62,54,541);g.clip();const G=g.createLinearGradient(0,60,0,600);G.addColorStop(0,col('#23272b',C.hot,on));G.addColorStop(1,col('#23272b',C.warm,on*P(t,49.2,50)));g.fillStyle=G;g.fillRect(-27,62,54,541);
 for(let i=0;i<46;i++){const s=((t-49)*(.9+.5*rnd(i))+rnd(i+50))%1;if(t>49&&62+s*560<62+(t-49)*900)puff((rnd(i+9)-.5)*34,62+s*560,17+12*rnd(i),.8*on)}g.restore();
 // 고무 손잡이
 rr(-68,350,42,112,10);fs('#2A2D31');rr(26,350,42,112,10);fs('#2A2D31');for(let i=0;i<4;i++){g.fillStyle='#565b61';g.fillRect(-60,366+i*24,26,6);g.fillRect(34,366+i*24,26,6)}
 // 끝에서 뿜는 스팀
 if(t>49.7)for(let i=0;i<40;i++){const s=((t-49.7)*(1.1+.5*rnd(i))+rnd(i+70))%1,d=(i%2?1:-1)*(.15+.45*rnd(i+3));if(s<(t-49.7)*2)puff(d*190*s,630+s*150,14+52*s,.75*(1-s))}
 g.restore();
 heat(120,330,120,t,S(t,52.4,53.4));heat(415,300,120,t+.4,S(t,52.8,53.8));heat(105,560,110,t+.8,S(t,53.2,54.2));heat(392,540,110,t+1.1,S(t,53.6,54.6));
 tag(552,150,'뜨거운 스팀',{al:'r',sz:28,k:O(t,49.9,50.2),c:C.yel})})},

tamp:{a:752.9,b:769.9,f:t=>panel(t,752.9,769.9,t<763.3?'포터필터 단면':'추출할 때',()=>{
 const X=225,Y=400,w=270,d=170;
 const tilt=.17*S(t,759.4,760.6),lift=S(t,762.6,763.3),ch=t>763.3;
 const down=t<759?S(t,753.3,755.2):mix(1,1,0);
 const again=1-S(t,758.9,759.4)*(1-S(t,759.7,760.9)); // 잠깐 들었다가 삐딱하게 다시 누름
 const pr=t<758.9?down:1;const top=t<759.4?mix(135,104,down):104;
 const a=t<759.4?0:.17*S(t,759.7,760.9);
 const h=q=>{const loose=t<759.2?(1-down)*(10*Math.sin(q*9)+8*Math.sin(q*23)):0;return top+loose+Math.tan(a)*w*(q-.5)*-1};
 const run=P(t,763.7,765.4);
 filter(X,Y,w,d,(L,R,B)=>{
  if(ch){const wt=O(t,763.3,763.9);g.fillStyle=C.cold;g.fillRect(L,B-d*.99*wt,w,d)}
  bed(L,R,B,h);
  if(ch&&run>0){const p=[[R-30,B-h(.9)-6],[R-44,B-h(.85)+26],[R-26,B-34],[R-38,B+4]];const n=Math.max(2,Math.ceil(run*4));flow(p.slice(0,n),20,C.cold,t)}
 });
 if(ch){// 위에서 내려오는 물
  const k=O(t,763.3,763.8);rr(X-150,Y-150,300,62,10);fs(C.steel);rr(X-60,Y-210,120,62,8);fs(C.steel2);for(let i=0;i<7;i++){const x=X-114+i*38,s=(t*2.4+rnd(i))%1;if(k>.5)drop(x,Y-78+s*70,8)}
  const out=P(t,765.2,765.7);if(out>0){const pale=S(t,766.8,769.2);const cc=col('#7A4320','#E2B06A',pale);g.save();flow([[X+24,Y+d+92],[X+24,mix(Y+d+92,760-58*P(t,765.7,769.6),out)]],15,cc,t);g.restore()}
  cup(X,Y+292,58*P(t,765.7,769.6),col('#5A3218','#D9A860',S(t,766.8,769.2)));
  tag(552,150,'한쪽으로만 추출',{al:'r',sz:28,c:C.yel,k:O(t,765.2,765.5)});
  if(t>765.2)arrow(X+186,Y-104,X+122,Y+10)
 }
 if(!ch){const y0=t<759.4?Y+d-top:Y+d-104;const up=t<758.9?(1-down)*150:(1-S(t,759.7,760.9))*S(t,758.9,759.3)*95+lift*230;
  tamper(X,y0-up,w-10,a);
  const ok=O(t,756.6,756.9)*(1-P(t,758.9,759.1));
  g.save();g.globalAlpha*=t<759.4?ok:O(t,760.9,761.2)*(1-lift);g.setLineDash([16,12]);g.beginPath();g.moveTo(40,Y-26);g.lineTo(424,Y-26);g.lineWidth=6;g.strokeStyle=C.cream;g.stroke();g.restore();
  tag(552,150,'수평',{al:'r',sz:34,k:ok,c:C.yel});tag(552,150,'기울어짐',{al:'r',sz:34,k:O(t,760.9,761.2)*(1-lift),c:C.yel})}
})},

cup1:{a:900.9,b:922.6,f:t=>panel(t,900.9,922.6,'도징컵 안쪽',()=>cupScene(t))},
cup2:{a:926.4,b:940.5,f:t=>panel(t,926.4,940.5,'도징컵 안쪽',()=>cupScene(t))},

boiler:{a:1178.4,b:1205.9,f:t=>panel(t,1178.4,1205.9,'열교환식 싱글 보일러',()=>{
 const fl=S(t,1192.1,1192.6)*(1-S(t,1201.4,1202)),T=1-.5*S(t,1192.9,1200.6),boil=1-S(t,1195.5,1200.4),ph=(cl(t,1192.1,1202)-1192.1);
 // 보일러
 rr(40,140,370,270,70);fs(C.steel);g.save();rr(58,158,334,234,56);g.clip();g.fillStyle='#EAF4F8';g.fillRect(40,140,380,280);g.beginPath();g.moveTo(40,232);for(let x=40;x<=420;x+=10)g.lineTo(x,232+5*Math.sin(x*.05+t*5));g.lineTo(420,420);g.lineTo(40,420);g.closePath();fs(C.hot,5);
 for(let i=0;i<34;i++){const s=(t*(.5+.5*rnd(i))+rnd(i+20))%1;g.beginPath();g.arc(60+330*rnd(i+4),394-s*158,4+6*rnd(i+8),0,7);g.fillStyle='rgba(255,255,255,.55)';g.fill()}
 for(let i=0;i<9;i++)puff(80+290*rnd(i+31)+10*Math.sin(t+i),195+14*Math.sin(t*1.3+i*2),34,.7);g.restore();rr(58,158,334,234,56);fs(null,5);
 // 열교환 관
 const pt=[[20,470],[96,470],[96,330],[356,330],[356,282],[470,282],[470,372]];
 g.save();g.lineJoin='round';g.lineCap='butt';g.beginPath();pt.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.lineWidth=64;g.strokeStyle=C.ink;g.stroke();g.lineWidth=53;g.strokeStyle=C.steel;g.stroke();g.lineWidth=40;g.strokeStyle=C.ink;g.stroke();g.restore();
 let tot=0;const seg=pt.slice(1).map((q,i)=>{const l=Math.hypot(q[0]-pt[i][0],q[1]-pt[i][1]);tot+=l;return l});
 const at=s=>{let r=s*tot;for(let i=0;i<seg.length;i++){if(r<=seg[i]||i==seg.length-1)return[mix(pt[i][0],pt[i+1][0],r/seg[i]),mix(pt[i][1],pt[i+1][1],r/seg[i])];r-=seg[i]}};
 const temp=s=>{const st=s<.18?0:1,mv=cl((s-.12)/.75)*.55;return mix(st,mv,S(t,1192.4+s*4,1194.6+s*6))};
 for(let i=0;i<200;i++){const[x,y]=at(i/199);g.beginPath();g.arc(x,y,14,0,7);g.fillStyle=ramp(temp(i/199));g.fill()}
 for(let i=0;i<30;i++){const s=(rnd(i)+ph*.16)%1,[x,y]=at(s),h=temp(s);if(h>.6){g.beginPath();g.arc(x+9*Math.sin(t*9+i),y+8*Math.cos(t*11+i*2),4.5,0,7);g.fillStyle=`rgba(255,255,255,${.95*boil})`;g.fill()}else if(fl>0){g.beginPath();g.arc(x,y,3.5,0,7);g.fillStyle='rgba(255,255,255,.7)';g.fill()}}
 // 그룹헤드와 나오는 물
 rr(400,368,140,66,12);fs(C.steel);rr(420,432,100,24,6);fs(C.steel2);
 if(fl>0){const c=ramp(T);for(let i=0;i<4;i++)flow([[436+i*23,462],[436+i*23,462+245*O(t,1192.1,1192.7)]],9*fl+1,c,t+i*.2)}
 for(let i=0;i<20;i++){const s=(t*.8+rnd(i))%1;puff(470+(rnd(i+3)-.5)*150,640-s*180,18+34*s,.75*fl*boil*(1-s))}
 poly([[380,706],[560,706],[546,760],[394,760]],C.steel2);
 // 온도계
 thermo(96,540,150,mix(.18,.95,T),ramp(T));g.fillStyle=C.ink;
 const yh=540+8,yi=540+150-126*.565-8;g.fillRect(122,yh+6,26,6);g.fillRect(122,yi,26,6);
 tag(158,yh-14,'100도 가까이',{sz:26,c:T>.8?C.yel:C.cream});tag(158,yi-19,'추출하기 좋은 온도',{sz:24,c:T<.56?C.yel:C.cream})
 if(t>1192.1)0;tag(552,150,'물 흘리기',{al:'r',sz:28,c:C.yel,k:O(t,1192.1,1192.4)*(1-P(t,1201.5,1201.8))})
})},

imp:{a:1338.4,b:1356.2,f:t=>panel(t,1338.4,1356.2,'머신 안쪽 유량계',()=>{
 const k=P(t,1341.3,1350.4),e=k,n=Math.round(100*e),on=t>1341.3&&k<1,ang=e*100*.55;
 const X=290,Y=270;
 // 관
 flow([[-20,Y-62],[X,Y-62]],44,C.cold,on?t:0,on);flow([[X+60,Y+62],[500,Y+62],[500,492],[X,492],[X,520]],30,C.cold,on?t:0,on);
 g.beginPath();g.arc(X,Y,140,0,7);fs(C.steel);g.beginPath();g.arc(X,Y,114,0,7);fs('#9CC3FF',5);
 if(on)for(let i=0;i<14;i++){const a=ang*1.0+i*.45,r=60+40*rnd(i);g.beginPath();g.arc(X+r*Math.cos(a),Y+r*Math.sin(a),4,0,7);g.fillStyle='rgba(255,255,255,.85)';g.fill()}
 g.save();g.translate(X,Y);g.rotate(ang);for(let i=0;i<6;i++){g.rotate(Math.PI/3);g.beginPath();g.moveTo(-9,-14);g.bezierCurveTo(-30,-50,-24,-86,4,-102);g.bezierCurveTo(22,-84,16,-46,11,-14);g.closePath();fs(i?C.cream:C.yel,5)}g.beginPath();g.arc(0,0,21,0,7);fs(C.steel2,5);g.restore();
 tag(552,130,'임펠러',{al:'r',sz:28,k:O(t,1341.4,1341.7)});if(t>1341.4)lead(484,180,X+72,Y-66);
 // 숫자
 rr(136,432-6,0,0,0);
 // 그룹, 컵, 저울
 rr(X-70,516,140,36,8);fs(C.steel);
 const cx=X;if(k>0&&k<1)for(const s of[-12,12])flow([[cx+s,556],[cx+s,640]],8,'#7A4320',t);
 cup(cx,600,64*k,'#5A3218');
 rr(cx-130,698,260,66,12);fs('#23272b');g.font='800 40px Pretendard';g.fillStyle='#8FE3FF';g.textAlign='center';g.textBaseline='middle';g.fillText((30*k).toFixed(1)+' g',cx,733);
 // 바퀴 수
 const pop=1+.12*Math.max(0,1-Math.abs(t-1350.5)/.25);g.save();g.translate(118,462);g.scale(pop,pop);tag(-0,-34,n+'바퀴',{al:'c',sz:46,c:k>=1?C.yel:C.cream});g.restore();
 tag(34,86+14,'예시',{sz:22});
 tag(552,574,'추출 끝',{al:'r',sz:32,c:C.yel,k:O(t,1351.9,1352.2)})
})}};
function cupScene(t){const X=225,w=250,d=130,Yb=520;
 const one=t<924,fl=one?S(t,904.4,905.5):1,fall=one?P(t,904.95,905.75):1;
 // 용기 움직임
 let dx=0,dy=0,vs=0;if(one){const k=S(t,906,906.3)*(1-S(t,908.6,909.2));dx=26*Math.sin((t-906)*11)*k}else{const k=S(t,926.7,927)*(1-S(t,929.4,929.9)),w0=(t-926.7)*2*Math.PI*.78;dy=-54*Math.max(0,Math.sin(w0))*k;vs=k*Math.max(0,Math.sin(w0-.9));const m=S(t,931.7,932)*(1-P(t,932.4,936.4));dx=48*Math.sin((t-931.7)*10.5)*m}
 const lift=one?S(t,911.1,911.9):S(t,936.8,937.7);
 const mixk=one?0:P(t,926.8,936.2);
 const wall=q=>28+212*S(q,.12,.95),mound=q=>28+(q<.7?195*S(q,.08,.7):mix(195,98,S(q,.7,1))),un=q=>mix(wall(q),mound(q),one?S(t,911.1,911.7):1),flat=q=>128;
 const slosh=dx*1.1;
 const h=q=>{const s=one?S(t,905.6,908.6):0;let v=mix(un(q)+(one?(1-s)*24*Math.sin(q*14):0),flat(q),one?0:S(t,927,936.3));v+=slosh*(q-.5)*-1.0;return Math.max(14,v*(1-.35*vs))};
 const uv=i=>{const u0=rnd(i),u1=rnd(i+4000),v0=rnd(i+999),v1=rnd(i+5000),a=.75*rnd(i+77),k=S(mixk,a,a+.25);return[mix(u0,u1,k),mix(v0,v1,k)]};
 const tone=i=>rnd(i)<.5?C.cofL:C.cofD;
 g.save();g.translate(dx,dy);const pv=[X,430];g.translate(...pv);g.rotate(Math.PI*(1-fl));{const z=1-.3*Math.sin(Math.PI*fl);g.scale(z,z)}g.translate(-pv[0],-pv[1]);
 const B=Yb+d,L=X-w/2,R=X+w/2;
 // 컵(뒤쪽)
 const cy=Yb-250-lift*560;g.save();g.globalAlpha*=1-.0*lift;rr(L-6,cy,w+12,252,16);g.fillStyle='rgba(225,232,238,.55)';g.fill();g.restore();
 {const c=one?(1-O(t,901.2,902.2)):0;g.save();g.translate(0,c*330);filter(X,Yb,w,d,()=>{});g.restore()}
 if(fl<.5){g.save();g.translate(0,cy+8);g.scale(1,-1);bed(L+5,R-5,0,q=>124+6*Math.sin(q*11),{uv:i=>{const c=uv(i);return[1-c[0],c[1]]},tone});g.restore()}
 else bed(L+5,R-5,B-5,fall<1?q=>Math.max(6,h(q)*fall):h,{uv,tone,fly:i=>vs*190*rnd(i+300)+(1-fall)*(1-fall)*(120+110*rnd(i+60))});
 g.beginPath();g.moveTo(L-6,cy+252);g.lineTo(L-6,cy+16);g.quadraticCurveTo(L-6,cy,L+10,cy);g.lineTo(R-10,cy);g.quadraticCurveTo(R+6,cy,R+6,cy+16);g.lineTo(R+6,cy+252);g.lineWidth=19;g.strokeStyle=C.ink;g.lineCap='round';g.stroke();g.lineWidth=9;g.strokeStyle=C.dark;g.stroke();
 g.restore();
 if(one){if(t>906.1&&t<908.9){arrow(X-20,212,X-120,212);arrow(X+20,212,X+120,212)}
  tag(552,150,'한쪽에만 쌓임',{al:'r',sz:30,c:C.yel,k:O(t,912.7,913)});if(t>912.7){const q=9*Math.sin(t*6);if(t>918.8&&t<920.3)arrow(X-84,430+q,X-84,540+q);else arrow(X+88,240+q,X+88,325+q)}}
 else{if(t>926.8&&t<929.7){arrow(500,300,500,200);arrow(500,340,500,440)}
  if(t>931.7&&t<936.3){arrow(X-20,212,X-120,212);arrow(X+20,212,X+120,212)}
  tag(552,150,'고르게 섞임',{al:'r',sz:30,c:C.yel,k:O(t,937.9,938.2)})}
}
