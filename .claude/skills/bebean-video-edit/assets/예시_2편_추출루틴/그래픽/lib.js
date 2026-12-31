// 공통 그림 도구. 패널 580x800, 캔버스 640x860
const C={blue:'#19AEEB',ink:'#141414',cream:'#F5F0DF',yel:'#F9C846',steel:'#C9CDD1',steel2:'#9AA0A6',dark:'#4A4F55',cof:'#5A3218',cofD:'#3A1E0D',cofL:'#A56A3A',hot:'#E4512B',warm:'#F3A25C',cold:'#3E7BF6',white:'#FFFFFF'};
const cv=document.getElementById('c'),g=cv.getContext('2d');
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k;
const P=(t,a,b)=>cl((t-a)/(b-a)),S=(t,a,b)=>{const k=P(t,a,b);return k*k*(3-2*k)},O=(t,a,b)=>1-Math.pow(1-P(t,a,b),3);
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const col=(a,b,k)=>{const A=hex(a),B=hex(b);k=cl(k);return `rgb(${A.map((v,i)=>Math.round(mix(v,B[i],k))).join(',')})`};
const ramp=(k)=>k<.5?col(C.cold,C.warm,k*2):col(C.warm,C.hot,k*2-1); // 0 차가움 .5 추출온도 1 과열
function rr(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function fs(f,lw=6,s=C.ink){if(f){g.fillStyle=f;g.fill()}if(lw){g.lineWidth=lw;g.strokeStyle=s;g.lineJoin='round';g.lineCap='round';g.stroke()}}
function poly(p,f,lw=6,close=true){g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));if(close)g.closePath();fs(f,lw)}
function tag(x,y,s,{c=C.cream,sz=30,al='l',k=1}={}){if(k<=0)return;g.save();g.font=`700 ${sz}px Pretendard`;const w=g.measureText(s).width+sz*1.0,h=sz*1.65;if(al=='c')x-=w/2;if(al=='r')x-=w;
 g.translate(x+w/2,y+h/2);g.scale(mix(.7,1,k),mix(.7,1,k));g.globalAlpha*=k;g.translate(-w/2,-h/2);
 rr(5,6,w,h,9);fs(C.ink,4);rr(0,0,w,h,9);fs(c,4);g.fillStyle=C.ink;g.textBaseline='middle';g.textAlign='center';g.fillText(s,w/2,h/2+2);g.restore()}
function lead(x1,y1,x2,y2,k=1){g.save();g.globalAlpha*=k;g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.lineWidth=4;g.strokeStyle=C.ink;g.stroke();g.beginPath();g.arc(x2,y2,7,0,7);fs(C.cream,4);g.restore()}
function arrow(x1,y1,x2,y2,c=C.yel,w=16){const a=Math.atan2(y2-y1,x2-x1),L=Math.hypot(x2-x1,y2-y1),h=w*1.5;g.save();g.translate(x1,y1);g.rotate(a);poly([[0,-w/2],[L-h,-w/2],[L-h,-h],[L,0],[L-h,h],[L-h,w/2],[0,w/2]],c,5);g.restore()}
function puff(x,y,r,a){g.save();g.globalAlpha*=a;const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,'rgba(255,255,255,.95)');q.addColorStop(.55,'rgba(255,255,255,.6)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.beginPath();g.arc(x,y,r,0,7);g.fill();g.restore()}
function glow(x,y,r,c,a){g.save();g.globalAlpha*=a;const q=g.createRadialGradient(x,y,0,x,y,r);const[R,G,B]=hex(c);q.addColorStop(0,`rgba(${R},${G},${B},.9)`);q.addColorStop(1,`rgba(${R},${G},${B},0)`);g.fillStyle=q;g.beginPath();g.arc(x,y,r,0,7);g.fill();g.restore()}
function grain(x,y,r,i,c){g.beginPath();for(let k=0;k<6;k++){const a=k/6*6.283+rnd(i)*6,q=r*(.7+.5*rnd(i*7+k));k?g.lineTo(x+q*Math.cos(a),y+q*Math.sin(a)):g.moveTo(x+q*Math.cos(a),y+q*Math.sin(a))}g.closePath();fs(c,1.5,'#1d0e05')}
function heat(x,y,h,t,a,c=C.hot){g.save();g.globalAlpha*=a;g.beginPath();for(let k=0;k<=14;k++){const yy=y-h*k/14,xx=x+9*Math.sin(k*.9-t*7);k?g.lineTo(xx,yy):g.moveTo(xx,yy)}g.lineWidth=13;g.strokeStyle=C.ink;g.lineCap='round';g.stroke();g.lineWidth=7;g.strokeStyle=c;g.stroke();g.restore()}
function thermo(x,y,h,k,c){rr(x-20,y,40,h,20);fs(C.white,6);g.beginPath();g.arc(x,y+h+8,34,0,7);fs(c,6);const f=(h-24)*k;rr(x-9,y+h-f-8,18,f+20,9);g.fillStyle=c;g.fill()}
// 포터필터 단면. x=가운데, y=바스켓 윗선, w=안쪽 너비, d=깊이. inside() 는 안쪽 내용
function filter(x,y,w,d,inside,{handle=true}={}){const L=x-w/2,R=x+w/2;
 if(handle){rr(R+30,y+34,64,34,6);fs(C.steel2);rr(R+88,y+24,150,54,24);fs(C.cream)}
 poly([[L-34,y+6],[R+34,y+6],[R+34,y+74],[R+22,y+d+44],[x+46,y+d+58],[x+46,y+d+96],[x-46,y+d+96],[x-46,y+d+58],[L-22,y+d+44],[L-34,y+74]],C.steel2);
 poly([[L-12,y+6],[R+12,y+6],[R+12,y+d+24],[L-12,y+d+24]],'#2b2f33',0);
 g.save();g.beginPath();g.rect(L,-200,w,y+d+200);g.clip();g.fillStyle='#dfe3e6';g.fillRect(L,y,w,d);if(inside)inside(L,R,y+d);g.restore();
 g.beginPath();g.moveTo(L-26,y);g.lineTo(L,y);g.lineTo(L,y+d);g.lineTo(R,y+d);g.lineTo(R,y);g.lineTo(R+26,y);g.lineWidth=16;g.strokeStyle=C.ink;g.lineJoin='round';g.lineCap='round';g.stroke();g.lineWidth=7;g.strokeStyle=C.steel;g.stroke();
 for(let i=1;i<12;i++){g.fillStyle=C.ink;g.fillRect(L+w*i/12-3,y+d-4,6,9)}}
function tamper(x,y,w,a){g.save();g.translate(x,y);g.rotate(a);rr(-w/2,-46,w,46,6);fs(C.steel);g.fillStyle='rgba(255,255,255,.6)';g.fillRect(-w/2+14,-36,w-28,7);
 poly([[-34,-46],[34,-46],[22,-96],[-22,-96]],C.steel2);g.beginPath();g.moveTo(-26,-94);g.bezierCurveTo(-36,-150,-62,-170,-58,-206);g.bezierCurveTo(-52,-250,52,-250,58,-206);g.bezierCurveTo(62,-170,36,-150,26,-94);g.closePath();fs(C.white);g.restore()}
// 원두: 높이 함수 h(q) (q 0~1) 안에 알갱이를 고르게 채움
const N=460;
function bed(L,R,base,h,{fly=()=>0,uv=i=>[rnd(i),rnd(i+999)],tone=i=>rnd(i*3)<.5?C.cofL:C.cofD,body=C.cof,n=N,size=i=>5+4*rnd(i*5)}={}){
 const M=80,cs=[0];for(let i=0;i<M;i++)cs.push(cs[i]+Math.max(0,h((i+.5)/M)));const T=cs[M]||1,W=R-L;
 const p=[];for(let i=0;i<=M;i++)p.push([L+W*i/M,base-h(i/M)]);g.beginPath();g.moveTo(L-9,base+9);p.forEach(q=>g.lineTo(...q));g.lineTo(R+9,base+9);g.closePath();fs(body,5);
 for(let i=0;i<n;i++){const[u,v]=uv(i);let k=0,b=M;const m=u*T;while(b-k>1){const c=(k+b)>>1;cs[c]<=m?k=c:b=c}const q=(k+(m-cs[k])/((cs[k+1]-cs[k])||1))/M,r=size(i);
  grain(cl(L+W*q,L+r+3,R-r-3),base-r-(Math.max(0,h(q)-r*1.4))*v-fly(i),r,i,tone(i))}}
function drop(x,y,r,c=C.cold){g.beginPath();g.moveTo(x,y-r*1.7);g.bezierCurveTo(x+r*.4,y-r*.8,x+r,y-r*.2,x+r,y+r*.2);g.arc(x,y+r*.2,r,0,Math.PI);g.bezierCurveTo(x-r,y-r*.2,x-r*.4,y-r*.8,x,y-r*1.7);fs(c,4)}
// 흐르는 물줄기
function flow(p,w,c,t,dash=true){g.save();g.lineJoin='round';g.lineCap='round';g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.lineWidth=w+9;g.strokeStyle=C.ink;g.stroke();g.lineWidth=w;g.strokeStyle=c;g.stroke();if(dash){g.setLineDash([16,26]);g.lineDashOffset=-t*190;g.lineWidth=w*.28;g.strokeStyle='rgba(255,255,255,.75)';g.stroke()}g.restore()}
function panel(t,a,b,title,body){g.clearRect(0,0,640,860);const k=O(t,a,a+.3)*(1-P(t,b-.15,b));if(k<=0)return;g.save();g.globalAlpha=k;if(window.SMALL)g.scale(SMALL,SMALL);g.translate(20,20+24*(1-O(t,a,a+.3)));
 rr(7,8,580,800,30);g.fillStyle=C.ink;g.fill();rr(0,0,580,800,30);g.fillStyle=C.blue;g.fill();g.save();g.clip();body();g.restore();rr(0,0,580,800,30);fs(null,8);tag(290,26,title,{al:'c',sz:36});g.restore()}

function cup(cx,y,f,c){g.beginPath();g.arc(cx+88,y+40,26,0,7);fs(null,18);g.lineWidth=8;g.strokeStyle=C.white;g.stroke();const sh=()=>{g.beginPath();g.moveTo(cx-86,y);g.lineTo(cx+86,y);g.bezierCurveTo(cx+80,y+80,cx+50,y+92,cx,y+92);g.bezierCurveTo(cx-50,y+92,cx-80,y+80,cx-86,y);g.closePath()};
 g.save();sh();fs('rgba(255,255,255,.94)');g.clip();if(f>0){g.fillStyle=c;g.fillRect(cx-100,y+90-f,200,90);g.fillStyle='#D9A860';g.fillRect(cx-100,y+90-f,200,10)}g.restore();sh();fs(null)}
