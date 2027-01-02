// 아래 그림판: 가로 영상의 단면 그림(SC)을 세로 숏츠 크기에 맞춰 확대해 그린다
const RNG=Object.fromEntries(Object.entries(SC).map(([k,v])=>[k,[v.a,v.b]]));let TS=1;const tag0=tag;
tag=function(x,y,s,o={}){const q=o.sz||30,z=q*TS;tag0(x,y-(z-q)*.8,s,{...o,sz:z})};
const clock0=clock;let NOCLK=0;clock=function(...a){if(!NOCLK)clock0(...a)};
panel=function(t,a,b,title,body){body()};
function floorbar(y=742){rr(-900,y,2800,900,0);fs('#2b2f33',7);for(let i=0;i<24;i++){g.fillStyle='#14171a';rr(-420+i*78,y+22,52,16,8);g.fill()}}
function draw(p,t){TS=1;
 if(p.s=='crack13'){pane(t);if(p.f){const k=1-O(t,p.a,p.a+.3);if(k>0){g.fillStyle=C.blue;g.globalAlpha=k;g.fillRect(0,0,1080,1020);g.globalAlpha=1}}return}
 g.clearRect(0,0,1080,1020);g.fillStyle=C.blue;g.fillRect(0,0,1080,1020);
 const[sa,sb]=RNG[p.s],r=p.r||1,at=p.at??p.a,ts=cl(at+(t-p.a)*r,sa+.35,sb-.2),X0=p.L?345:60,X1=930,Y0=68,Y1=740;
 const fit=q=>{const[x0,y0,x1,y1]=q.slice(1),k=Math.min((X1-X0)/(x1-x0),(Y1-Y0)/(y1-y0));return[(x0+x1)/2,(y0+y1)/2,k]};
 let B=p.box,i=0;while(i+1<B.length&&t>=B[i+1][0])i++;const c=fit(B[i]),b=fit(B[Math.max(0,i-1)]),u=i?S(t,B[i][0],B[i][0]+.5):1,[cx,cy,k]=[0,1,2].map(j=>mix(b[j],c[j],u));
 const al=p.f?O(t,p.a,p.a+.35):1;g.save();g.globalAlpha=al;g.save();g.translate((X0+X1)/2,(Y0+Y1)/2);g.scale(k,k);g.translate(-cx,-cy);TS=Math.max(1,Math.min(1.35,1.42/k));NOCLK=p.noclk&&t>=p.noclk;SC[p.s].f(ts);NOCLK=0;g.restore();TS=1;g.restore();
 floorbar();g.save();g.globalAlpha=al;
 (p.L||[]).forEach(([t0,s,y,c],i)=>{const k=O(t,t0,t0+.3);if(t>=t0)tag0(60,y||100+i*86,s,{sz:s.length>6?36:42,c:c?C.yel:C.cream,k})});
 (p.tags||[]).forEach(([t0,t1,s,x,y,a,c])=>{if(t>=t0&&t<t1)tag0(x,y,s,{al:a||'l',sz:42,c:c?C.yel:C.cream,k:O(t,t0,t0+.3)})});g.restore()}
